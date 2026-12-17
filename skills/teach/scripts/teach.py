"""Local learning memory for $teach. UTF-8 JSON in/out, Python 3.10+, stdlib only."""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import sys
from tempfile import mkstemp

sys.dont_write_bytecode = True
import lookup
from notes import PACKAGE, outside_package
from store import apply


DEFAULT = Path.home() / "Documents" / "Codex" / "Teach"
POINTER = DEFAULT / ".teach" / "location.json"


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", type=Path, help="Use this library for one command without changing the default")
    subs = parser.add_subparsers(dest="command", required=True)
    subs.add_parser("status", help="Check initialization, formats and recent topics without making changes")
    init = subs.add_parser("init", help="Create a library with a format the learner has approved")
    init.add_argument("--location", type=Path, help="Remember a custom location during initial setup")
    choice = "Use default for the reference folder under the Teach home, an absolute directory, or none to disable"
    init.add_argument("--reference", metavar="CHOICE", help=choice)
    reference = subs.add_parser("reference", help="Show or set the external reference folder")
    reference.add_argument("reference", nargs="?", metavar="CHOICE", help=choice)
    edit = subs.add_parser("apply", help="Apply an array of operations in a single transaction")
    edit.add_argument("--key", help="Reuse this key when retrying the same batch")
    for command in (init, edit):
        command.add_argument("--input", type=Path, help="Read UTF-8 JSON from a file (default is standard input)")
    tree = subs.add_parser("tree", help="List topics and parents, optionally under a specific topic ID")
    tree.add_argument("id", nargs="?")
    find = subs.add_parser("find", help="Search topics, learner statements, teaching details and artifact titles")
    find.add_argument("query")
    find.add_argument("--topics-only", action="store_true", help="Search only topics and aliases")
    context = subs.add_parser("context", help="Get teaching context for one or more topics")
    context.add_argument("ids", nargs="+")
    context.add_argument("--legacy-preferences", action="store_true", help="Include historical preferences for compatibility with older queries")
    subs.add_parser("legacy-preferences", help="List historical preferences still available for optional migration to a note")
    for command in (find, context):
        command.add_argument("--limit", type=int, default=12, help="Maximum records per group")
    subs.add_parser("export", help="Export learning records and indexes as portable JSON")
    args = parser.parse_args()
    if getattr(args, "limit", 1) <= 0:
        parser.error("--limit must be greater than zero")
    return args


def location(args):
    requested = getattr(args, "location", None)
    override = args.home or os.environ.get("TEACH_HOME")
    if requested is not None:
        if override or POINTER.exists() or (DEFAULT / ".teach" / "learning.sqlite3").exists():
            raise ValueError("A library is already configured. Use --home to select a separate library.")
        if not requested.expanduser().is_absolute():
            raise ValueError("--location must be an absolute path.")
        return requested.expanduser().resolve()
    if override:
        return Path(override).expanduser().resolve()
    if POINTER.exists():
        path = Path(json.loads(POINTER.read_text(encoding="utf-8"))["home"])
        if not path.is_absolute():
            raise ValueError("The saved library location is invalid.")
        return path.resolve()
    return DEFAULT.resolve()


def read_ops(args, library):
    if args.input:
        if args.input.resolve().is_relative_to(library):
            raise ValueError("Study materials cannot be used as input for library operations.")
        raw = args.input.read_bytes()
    else:
        raw = sys.stdin.buffer.read()
    return json.loads(raw.decode("utf-8-sig"))


def reference_info(home, library, choice, *, create=False):
    """Resolve only the folder. Never enumerate files or import content into learning records."""
    if choice is None or choice == "none":
        return {"mode": "unset" if choice is None else "none", "path": None, "available": False}
    mode = "default" if choice == "default" else "custom"
    folder = home / "reference" if mode == "default" else Path(choice).expanduser()
    if not folder.is_absolute():
        raise ValueError("Choose default, none or an absolute reference directory.")
    path = outside_package(folder)
    if mode == "default" and path != folder:
        raise ValueError("The default reference directory is redirected. Select its target explicitly.")
    for reserved in (library, (home / ".teach").resolve(), PACKAGE):
        if path.is_relative_to(reserved) or reserved.is_relative_to(path):
            raise ValueError("Keep references separate from study materials, metadata and installed skills.")
    if not path.is_dir():
        if path.exists():
            raise ValueError("The reference path must be a directory.")
        if create:
            path.mkdir(parents=True, exist_ok=True)
    return {"mode": mode, "path": str(path), "available": path.is_dir()}


def read_reference(home, library, config):
    try:
        if config.is_symlink():
            raise ValueError("The reference setting must be a regular file.")
        try:
            saved = json.loads(config.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return reference_info(home, library, None)
        mode = saved["mode"]
        if mode not in ("default", "custom", "none"):
            raise ValueError("Unknown reference setting.")
        info = reference_info(home, library, saved["path"] if mode == "custom" else mode)
        if info["mode"] != mode or (mode == "custom" and info["path"] != saved["path"]):
            raise ValueError("The reference directory has changed targets.")
        return info
    except (OSError, ValueError, RuntimeError, KeyError, TypeError):
        # An unavailable or unsafe setting must not prevent access to the learner's own records.
        return {"mode": "invalid", "path": None, "available": False}


def save_reference(config, info):
    if config.is_symlink():
        raise ValueError("The reference setting must be a regular file.")
    saved = {"mode": info["mode"]}
    if info["mode"] == "custom":
        saved["path"] = info["path"]
    fd, tmp = mkstemp(dir=config.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as output:
            json.dump(saved, output, ensure_ascii=False)
        os.replace(tmp, config)
    finally:
        Path(tmp).unlink(missing_ok=True)
    return info


def run(args):
    home = location(args)
    index = outside_package(home / ".teach" / "learning.sqlite3")
    library = outside_package(home / "library")
    base = {"home": str(home), "library": str(library)}
    config = index.parent / "reference.json"
    choice = getattr(args, "reference", None)
    init = args.command == "init"
    writing = init or args.command == "apply"
    if init:
        if args.location:
            outside_package(POINTER)
        if index.exists():
            raise ValueError("The library already exists. Use status or apply.")
        if config.exists() or config.is_symlink():
            raise ValueError("Reference settings already exist. Check the library location before setup.")
        ops = read_ops(args, library)
        if not isinstance(ops, list) or not any(
                isinstance(x, dict) and x.get("op") == "format" and x.get("enabled", True) for x in ops):
            raise ValueError("Initialization requires at least one approved format. A written description is enough.")
        index.parent.mkdir(parents=True, exist_ok=True)
        library.mkdir(parents=True, exist_ok=True)
    elif not index.is_file():
        if args.command == "status":
            return {**base, "initialized": False, "reference": reference_info(home, library, None)}
        raise ValueError("The library is uninitialized. Check its location with status first.")
    elif writing:
        ops = read_ops(args, library)

    # Build a new database at a unique temporary path, then publish without replacing another library.
    if init:
        fd, filename = mkstemp(dir=index.parent, suffix=".tmp")
        os.close(fd)
        target = Path(filename)
    else:
        target = index
    try:
        uri = target.as_uri() + ("?mode=rw" if writing else "?mode=ro")
        with closing(sqlite3.connect(uri, uri=True, timeout=15)) as db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys=ON")
            with db:
                if init:
                    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
                    db.executescript("BEGIN IMMEDIATE;\n" + schema)
                else:
                    db.execute("BEGIN IMMEDIATE" if writing else "BEGIN")
                if db.execute("PRAGMA user_version").fetchone()[0] != 1:
                    raise ValueError("Unsupported library version. No changes were written.")
                if args.command == "reference" and choice is not None:
                    selected = reference_info(home, library, choice, create=True)
                    return {**base, "reference": save_reference(config, selected)}
                if args.command in ("status", "context", "reference"):
                    base["reference"] = read_reference(home, library, config)
                    if args.command == "reference":
                        return base
                if writing:
                    response = apply(db, ops, library, getattr(args, "key", None))
                elif args.command == "status":
                    return {**base, "initialized": True, **lookup.status(db)}
                elif args.command == "tree":
                    return lookup.tree(db, args.id)
                elif args.command == "find":
                    return lookup.find(db, args.query, args.limit, args.topics_only)
                elif args.command == "context":
                    return {**base, **lookup.context(db, args.ids, args.limit, args.legacy_preferences)}
                elif args.command == "legacy-preferences":
                    return {"historical_only": lookup.legacy_preferences(db)}
                else:
                    return lookup.export(db)
        if init:
            # A bad folder must fail before publishing the database or a saved home pointer.
            selected = reference_info(home, library, choice, create=True)
            if os.name == "nt":
                target.rename(index)  # On Windows rename fails if the destination exists.
            else:
                os.link(target, index)
            if args.location and home != DEFAULT.resolve():
                POINTER.parent.mkdir(parents=True, exist_ok=True)
                with POINTER.open("x", encoding="utf-8") as out:
                    json.dump({"home": str(home)}, out, ensure_ascii=False)
            base["reference"] = save_reference(config, selected) if choice is not None else selected
        return {**base, "initialized": True, **response}
    finally:
        if init:
            target.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        print(json.dumps(run(arguments()), ensure_ascii=False, separators=(",", ":")))
    except (ValueError, TypeError, KeyError, sqlite3.Error, OSError, RuntimeError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)
