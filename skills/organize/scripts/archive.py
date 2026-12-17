"""Local Test library. Reading snapshots does not open linked materials."""
import argparse
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import sys

sys.dont_write_bytecode = True
from notes import SKILL, outside_package

DEFAULT = Path.home() / "Documents" / "Codex" / "Test"
POINTER = DEFAULT / ".test" / "location.json"
APP_ID = 0x54464C57  # TFLW


def require(ok, message):
    if not ok:
        raise ValueError(message)


def location(args):
    selected = getattr(args, "location", None)
    override = args.home or os.environ.get("TONGFLOW_TEST_HOME")
    if selected:
        require(not override, "Remove --home and TONGFLOW_TEST_HOME before changing the saved location.")
        path = DEFAULT if selected == "default" else Path(selected)
    elif override:
        path = Path(override)
    elif POINTER.exists() or POINTER.is_symlink():
        require(not POINTER.is_symlink(), "The location file must not be a symlink.")
        path = Path(json.loads(POINTER.read_text(encoding="utf-8"))["home"])
    else:
        path = DEFAULT
    path = path.expanduser()
    require(path.is_absolute(), "Choose an absolute Test home.")
    home = outside_package(path)
    require((home / ".test").resolve() == home / ".test", "The Test metadata directory is redirected.")
    return home


def goal_file(home, key):
    require(re.fullmatch(r"[a-z0-9][a-z0-9_-]*", key)
            and not re.fullmatch(r"con|prn|aux|nul|com\d|lpt\d", key),
            "Use a portable lowercase goal ID with letters, digits, underscores or hyphens.")
    path = home / "goals" / key / "goal.md"
    require(outside_package(path) == path, "The goal file is redirected.")
    return path


def version(state, raw):
    return hashlib.sha256(state.encode() + b"\0" + raw).hexdigest()


def artifact(home, name):
    require(isinstance(name, str) and name.strip() and not Path(name).anchor and ".." not in Path(name).parts,
            "Use relative paths inside the Test library.")
    path = outside_package(home / name)
    require(path != home and path.is_relative_to(home) and path.relative_to(home).parts[0].lower()
            not in (".test", "goals") and path.is_file(), f"Invalid or missing artifact {name!r}.")
    return path


def fingerprint(path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def check_files(home, record):
    result = {}
    for role, name in record.get("files", {}).items():
        try:
            actual = fingerprint(artifact(home, name))
            original = record.get("fingerprints", {}).get(role)
            result[role] = "unverified" if not original else "unchanged" if actual == original else "changed"
        except (ValueError, OSError, RuntimeError) as exc:
            result[role] = {"unavailable": str(exc)}
    return result


def current_goal(db, home, key):
    path = goal_file(home, key)
    row = db.execute("SELECT state FROM goals WHERE id=?", (key,)).fetchone()
    require(row and row["state"] != "deleted", f"No current goal {key!r}.")
    raw = path.read_bytes()
    body = raw.decode("utf-8-sig")
    require(body.strip(), f"Empty goal at {path}. Check your edits.")
    return dict(id=key, path=str(path), state=row["state"], revision=version(row["state"], raw),
                title=body.strip().splitlines()[0].lstrip("# "), text=body)


def status(db, home):
    goals = []
    for key, in db.execute("SELECT id FROM goals WHERE state!='deleted' ORDER BY id"):
        try:
            info = current_goal(db, home, key)
            del info["text"]
            goals.append(info)
        except (OSError, ValueError) as exc:
            goals.append(dict(id=key, error=str(exc)))
    return dict(home=str(home), initialized=True, goals=goals)


def history(db, args):
    filters, values = [], []
    for name in ("kind", "parent"):
        value = getattr(args, name)
        if value:
            filters.append(f"r.{name}=?")
            values.append(value)
    for name in ("goal", "topic"):
        value = getattr(args, name)
        if value:
            filters.append(f"EXISTS (SELECT 1 FROM record_{name}s WHERE record=r.id AND {name}=?)")
            values.append(value)
    require(args.limit > 0 and args.offset >= 0, "Use a positive limit and a nonnegative offset.")
    where = " AND ".join(filters) or "1"
    rows = db.execute(f"""SELECT id,kind,title,at,parent,digest AS revision FROM records r WHERE {where}
        ORDER BY at DESC,rowid DESC LIMIT ? OFFSET ?""", (*values, args.limit + 1, args.offset)).fetchall()
    return dict(records=[dict(r) for r in rows[:args.limit]], more=len(rows) > args.limit)


def read(db, home, args):
    if args.command == "status":
        return status(db, home)
    if args.command == "goal":
        if args.history:
            return [dict(r) for r in db.execute(
                "SELECT revision,state,at FROM versions WHERE goal=? ORDER BY rowid DESC", (args.id,))]
        if args.revision:
            row = db.execute("SELECT * FROM versions WHERE goal=? AND revision=?",
                             (args.id, args.revision)).fetchone()
            require(row, "Unknown saved goal revision.")
            return dict(row)
        return current_goal(db, home, args.id)
    if args.command == "history":
        return history(db, args)
    if args.command in ("show", "check"):
        row = db.execute("SELECT data FROM records WHERE id=?", (args.id,)).fetchone()
        require(row, "Unknown record.")
        record = json.loads(row[0])
        return check_files(home, record) if args.command == "check" else record
    if args.command == "export":
        return dict(schema=1, current=[current_goal(db, home, g["id"]) for g in status(db, home)["goals"]],
                    versions=[dict(r) for r in db.execute("SELECT * FROM versions")],
                    records=[json.loads(r[0]) for r in db.execute("SELECT data FROM records")])


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", help="Use a Test directory for this command only")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status", help="Locate the archive and list current goals")
    goal = commands.add_parser("goal", help="Read a goal or its saved versions")
    goal.add_argument("id")
    group = goal.add_mutually_exclusive_group()
    group.add_argument("--history", action="store_true")
    group.add_argument("--revision")
    if SKILL != "teach":
        query = commands.add_parser("history", help="Find records without opening answers or reports")
        for name in ("kind", "parent", "goal", "topic"):
            query.add_argument("--" + name)
        query.add_argument("--limit", type=int, default=20)
        query.add_argument("--offset", type=int, default=0)
        commands.add_parser("show").add_argument("id")
        commands.add_parser("check", help="Compare linked files with their saved fingerprints").add_argument("id")
        commands.add_parser("export", help="Export private metadata and inline data without attachments")
    writers = set()
    if SKILL in ("eval", "testme"):
        import ledger
        writers = ledger.commands(commands, SKILL)
    args = parser.parse_args()
    home = location(args)
    index = home / ".test" / "index.sqlite3"
    require(not index.is_symlink(), "Use a regular file for the Test index.")
    if args.command == "init":
        ledger.initialize(home, index, args.location, POINTER, APP_ID)
    if not index.is_file():
        require(not index.exists() and args.command == "status", "Check the Test location before initialization.")
        return dict(home=str(home), initialized=False, goals=[])
    writing = args.command in writers
    uri = index.as_uri() + ("?mode=rw" if writing else "?mode=ro")
    with closing(sqlite3.connect(uri, uri=True, timeout=15)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE" if writing else "BEGIN")
        require(db.execute("PRAGMA application_id").fetchone()[0] == APP_ID
                and db.execute("PRAGMA user_version").fetchone()[0] == 1,
                "Unrecognized Test index or unsupported version.")
        if args.command == "init":
            return status(db, home)
        if writing:
            return ledger.write(db, home, args)
        return read(db, home, args)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        print(json.dumps(run(), ensure_ascii=False, allow_nan=False))
    except (ValueError, TypeError, KeyError, OSError, RuntimeError, sqlite3.Error, ArithmeticError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)
