"""Read selected Teach v1 evidence without loading handouts, writing records or scanning sources."""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import sys

sys.dont_write_bytecode = True
from notes import outside_package


def teach_home(override):
    default = Path.home() / "Documents" / "Codex" / "Teach"
    pointer = default / ".teach" / "location.json"
    path = override or os.environ.get("TEACH_HOME")
    if not path and pointer.exists():
        path = json.loads(pointer.read_text(encoding="utf-8"))["home"]
        if not Path(path).is_absolute():
            raise ValueError("Invalid saved Teach location.")
    return outside_package(Path(path or default).expanduser())


def reference(home):
    config = home / ".teach" / "reference.json"
    try:
        if config.is_symlink():
            raise ValueError
        obj = json.loads(config.read_text(encoding="utf-8"))
        mode = obj["mode"]
        if mode == "none":
            return {"mode": mode, "available": False}
        folder = home / "reference" if mode == "default" else Path(obj["path"])
        if mode not in ("default", "custom") or not folder.is_absolute() or outside_package(folder) != folder:
            raise ValueError
        for path in ((home / ".teach").resolve(), (home / "library").resolve()):
            if folder.is_relative_to(path) or path.is_relative_to(folder):
                raise ValueError
        return {"mode": mode, "path": str(folder), "available": folder.is_dir()}
    except FileNotFoundError:
        return {"mode": "unset", "available": False}
    except (ValueError, TypeError, KeyError, OSError, RuntimeError):
        return {"mode": "invalid", "available": False}


def run():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--home", help="Teach directory for this query")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--topic", action="append", help="Exact ID for direct evidence, repeat as needed")
    group.add_argument("--find", help="Search topics, learner wording and teaching details separately")
    group.add_argument("--teaching", action="store_true", help="Browse actual instruction including untagged records")
    group.add_argument("--goals", action="store_true", help="Historical goal statements only")
    p.add_argument("--offset", type=int, default=0)
    p.add_argument("--limit", type=int, default=40)
    args = p.parse_args()
    if args.limit < 1 or args.offset < 0:
        p.error("Use a positive limit and nonnegative offset.")
    if args.find is not None and not args.find.strip():
        p.error("Enter a search term.")
    home = teach_home(args.home)
    index = outside_package(home / ".teach" / "learning.sqlite3")
    info = dict(home=str(home), library=str(home / "library"), initialized=index.is_file())
    if not info["initialized"]:
        return info
    with closing(sqlite3.connect(index.as_uri() + "?mode=ro", uri=True, timeout=15)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        if db.execute("PRAGMA user_version").fetchone()[0] != 1:
            raise ValueError("Unsupported Teach version. Check your installation.")

        def page(name, sql, values=()):
            rows = db.execute(sql + " LIMIT ? OFFSET ?", (*values, args.limit + 1, args.offset)).fetchall()
            info[name] = [dict(r) for r in rows[:args.limit]]
            info[name + "_more"] = len(rows) > args.limit

        if not args.topic and not args.goals and not args.teaching:
            info["reference"] = reference(home)
            info["sources"] = [dict(r) for r in db.execute("SELECT name,ref FROM sources WHERE enabled=1")]
            needle = (args.find or "").strip().casefold()
            db.create_function("matches", 1, lambda s: needle in (s or "").casefold())
            page("topics", """SELECT * FROM topics t WHERE matches(id) OR matches(name) OR
                EXISTS(SELECT 1 FROM aliases WHERE topic=t.id AND matches(name)) ORDER BY t.rowid""")
            for topic in info["topics"]:
                topic["aliases"] = [r[0] for r in db.execute(
                    "SELECT name FROM aliases WHERE topic=?", (topic["id"],))]
            if not args.find:
                return info

        values = args.topic or []
        ids = ",".join("?" for _ in values)
        scope = "e.kind='goal'" if args.goals else "e.kind NOT IN ('preference','goal')"
        taught = ""
        if args.find:
            scope += " AND (matches(e.text) OR matches(e.context))"
            taught = "AND (matches(t.subject) OR matches(t.depth) OR matches(t.ref))"
        if values:
            known = {r[0] for r in db.execute(f"SELECT id FROM topics WHERE id IN ({ids})", values)}
            if known != set(values):
                raise ValueError("Unknown Teach topic ID. Check topic names and aliases first.")
            scope += f" AND e.id IN (SELECT event FROM event_topics WHERE topic IN ({ids}))"
            taught = f"AND t.id IN (SELECT teaching FROM teaching_topics WHERE topic IN ({ids}))"
            page("relations", f"SELECT * FROM relations WHERE src IN ({ids}) OR dst IN ({ids}) ORDER BY rowid",
                 values * 2)
            page("artifacts", f"""SELECT * FROM artifacts WHERE id IN
                (SELECT artifact FROM artifact_topics WHERE topic IN ({ids})) ORDER BY updated DESC,id""", values)
            for item in info["artifacts"]:
                item["topics"] = [r[0] for r in db.execute(
                    "SELECT topic FROM artifact_topics WHERE artifact=?", (item["id"],))]
        if not args.goals:
            if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='teachings'").fetchone():
                page("teaching", f"""SELECT t.* FROM teachings t WHERE
                    NOT EXISTS (SELECT 1 FROM teachings newer WHERE newer.supersedes=t.id) {taught}
                    ORDER BY t.at DESC,t.id DESC""", values)
                for item in info["teaching"]:
                    item["topics"] = [r[0] for r in db.execute(
                        "SELECT topic FROM teaching_topics WHERE teaching=?", (item["id"],))]
            else:
                info.update(teaching=[], teaching_more=False)
        if args.teaching:
            return info
        page("events", f"""SELECT * FROM events e WHERE {scope}
            AND NOT EXISTS (SELECT 1 FROM events newer WHERE newer.supersedes=e.id)
            ORDER BY at DESC,id DESC""", values)
        for event in info["events"]:
            event["topics"] = [r[0] for r in db.execute(
                "SELECT topic FROM event_topics WHERE event=?", (event["id"],))]
    return info


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        print(json.dumps(run(), ensure_ascii=False))
    except (ValueError, TypeError, KeyError, OSError, RuntimeError, sqlite3.Error) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)
