"""Writers for the private Test index. Agents choose the assessment and author the files."""
from contextlib import closing
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import sys
from tempfile import NamedTemporaryFile

from archive import artifact, current_goal, fingerprint, goal_file, require, version
from notes import outside_package, replace, snapshot


def commands(sub, skill):
    sub.add_parser("init", help="Initialize or select a Test home").add_argument(
        "--location", help="Remember an absolute path or default, leaving other archives in place")
    save = sub.add_parser("save", help="Register a completed document or assessment snapshot")
    save.add_argument("--input", required=True, help="JSON file or - for stdin")
    save.set_defaults(kinds=("eval",) if skill == "eval" else ("exam", "attempt", "grade"))
    writers = {"save"}
    if skill == "eval":
        for name in ("put-goal", "delete-goal"):
            p = sub.add_parser(name)
            writers.add(name)
            p.add_argument("id")
            p.add_argument("--expect", required=True, help="Current revision or missing for a new goal")
            if name == "put-goal":
                p.add_argument("--input", help="Full UTF-8 Markdown file or - for stdin")
                p.add_argument("--state", choices=("active", "paused", "completed"))
    return writers


def initialize(home, index, location, pointer, app_id):
    require(not any((p / ".teach" / "learning.sqlite3").is_file() for p in (home, *home.parents)),
            "Choose a separate Test home outside the Teach library.")
    if location:
        require(not pointer.is_symlink() and pointer.parent.resolve() == pointer.parent,
                "The Test location file is redirected.")
        pointer = outside_package(pointer)
        before = snapshot(pointer)
    if not index.exists():
        index.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=index.parent, delete=False) as tmp:
            temp = Path(tmp.name)
        try:
            with closing(sqlite3.connect(temp)) as db:
                db.executescript(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))
            try:
                if os.name == "nt":
                    temp.rename(index)
                else:
                    os.link(temp, index)
            except FileExistsError:
                pass  # Another initializer won. Validate its database before use.
        finally:
            temp.unlink(missing_ok=True)
    with closing(sqlite3.connect(index.as_uri() + "?mode=ro", uri=True, timeout=15)) as db:
        require(db.execute("PRAGMA application_id").fetchone()[0] == app_id
                and db.execute("PRAGMA user_version").fetchone()[0] == 1,
                "Unknown Test index. Check the location.")
    for folder in ("goals", "evaluations", "examinations", "reports"):
        path = home / folder
        require(outside_package(path) == path, f"Redirected folder {folder}.")
        path.mkdir(mode=0o700, exist_ok=True)
    if location:
        setting = json.dumps({"home": str(home)}).encode()
        try:
            replace(pointer, before["revision"], setting)
        except FileExistsError:
            if not pointer.is_file() or pointer.read_bytes() != setting:
                raise


def now():
    return datetime.now(timezone.utc).isoformat()


def read_input(name):
    return sys.stdin.buffer.read() if name == "-" else Path(name).read_bytes()


def remember(db, goal):
    db.execute("INSERT OR IGNORE INTO versions VALUES(?,?,?,?,?)",
               (goal["id"], goal["revision"], goal["state"], now(), goal["text"]))


def edit_goal(db, home, args):
    key = args.id
    path = goal_file(home, key)
    row = db.execute("SELECT state FROM goals WHERE id=?", (key,)).fetchone()
    if row:
        old = current_goal(db, home, key)
        require(old["revision"] == args.expect, "Goal changed. Read the latest text and reconcile edits.")
        remember(db, old)
        raw = path.read_bytes()
        require(version(old["state"], raw) == args.expect, "Goal changed during editing.")
        expected = hashlib.sha256(raw).hexdigest()
        if args.command == "delete-goal":
            db.execute("UPDATE goals SET state='deleted' WHERE id=?", (key,))
            path.unlink()
            return dict(id=key, deleted=True, history_preserved=True)
    else:
        require(args.command == "put-goal" and args.expect == "missing" and args.input,
                "Creating a goal requires --input and --expect missing.")
        expected = "missing"
        db.execute("INSERT INTO goals VALUES(?,'active')", (key,))
    if args.input:
        data = read_input(args.input)
        require(data.decode("utf-8-sig").strip(), "Provide a nonempty goal.")
        replace(path, expected, data)
    if args.state:
        db.execute("UPDATE goals SET state=? WHERE id=?", (args.state, key))
    goal = current_goal(db, home, key)
    remember(db, goal)
    return goal


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result and key.strip(), f"Duplicate or empty key {key!r}.")
        result[key] = value
    return result


def text(value):
    return isinstance(value, str) and value.strip()


def number(value):
    require(type(value) in (int, float), "Expected numeric marks.")
    mark = Decimal(str(value))
    require(mark.is_finite() and mark >= 0, "Marks must be finite and nonnegative.")
    return mark


def marks(record, parent):
    kind = record["kind"]
    if kind == "eval":
        require("points" not in record and "scores" not in record, "Keep scores in Testme.")
        return
    if parent and "points" in parent:
        if "points" in record and record["points"] != parent["points"]:
            require(kind == "grade" and text(record.get("reason")),
                    "Use the original scale or explain a rubric correction in the grade.")
        record.setdefault("points", parent["points"])
    points = record.get("points", {})
    require(isinstance(points, dict), "points must map item IDs to their maximum marks.")
    maxima = {key: number(value) for key, value in points.items()}
    if maxima:
        record["totals"] = {"available": str(sum(maxima.values()))}
    if "scores" not in record:
        require(kind != "grade" or not maxima, "Supply scores for a points-based grade.")
        return
    scores = record["scores"]
    require(kind == "grade" and maxima and isinstance(scores, dict) and scores.keys() == maxima.keys(),
            "Match the original points by item ID. Use null for unassessed items.")
    earned, assessed = Decimal(0), Decimal(0)
    pending = []
    for key, value in scores.items():
        if value is None:
            pending.append(key)
            continue
        mark = number(value)
        require(mark <= maxima[key], f"Score exceeds the maximum for {key!r}.")
        earned += mark
        assessed += maxima[key]
    record["totals"].update(earned=str(earned), assessed=str(assessed), unassessed=pending)


def save(db, home, args):
    record = json.loads(read_input(args.input).decode("utf-8-sig"), object_pairs_hook=unique)
    require(isinstance(record, dict) and text(record.get("id")) and text(record.get("title")),
            "Give the record an id, kind and title.")
    key, kind = record["id"], record["kind"]
    require(kind in args.kinds, "Use the skill that owns this kind of record.")
    require("totals" not in record and "fingerprints" not in record, "Totals and fingerprints are calculated.")
    raw = json.dumps(record, sort_keys=True, allow_nan=False).encode()
    digest = hashlib.sha256(raw).hexdigest()
    prior = db.execute("SELECT digest,data FROM records WHERE id=?", (key,)).fetchone()
    if prior:
        require(prior["digest"] == digest, "This ID already identifies different data. Use a new ID.")
        return json.loads(prior["data"])

    parent_id = record.get("parent")
    parent = None
    if parent_id is not None:
        row = db.execute("SELECT data FROM records WHERE id=?", (parent_id,)).fetchone()
        require(row, "Missing parent record.")
        parent = json.loads(row[0])
        require(parent["kind"] == {"attempt": "exam", "grade": "attempt"}.get(kind),
                "An attempt can reference an exam. A grade must reference an attempt.")
        for field in ("goals", "topics"):
            require(field not in record or record[field] == parent.get(field, {}),
                    f"Inherit {field} from the original record.")
            if field in parent:
                record[field] = parent[field]
    require(kind != "grade" or parent, "Grade a specific attempt.")
    goals = record.get("goals", {})
    topics = record.get("topics", {})
    require(isinstance(goals, dict) and isinstance(topics, dict) and all(map(text, topics.values())),
            "Map goal IDs to revisions and topic IDs to names.")
    if not parent:
        for goal, revision in goals.items():
            info = current_goal(db, home, goal)
            require(info["revision"] == revision, "Goal changed. Verify the current scope before saving.")
            remember(db, info)

    files = record.get("files", {})
    require(files or text(record.get("text")), "Supply linked files or inline text for this record.")
    require(isinstance(files, dict), "files must map roles to relative file paths.")
    if files:
        paths = {role: artifact(home, name) for role, name in files.items()}
        require(len(paths) == len(set(paths.values())), "Keep different artifacts in separate files.")
        record["fingerprints"] = {role: fingerprint(path) for role, path in paths.items()}
    marks(record, parent)
    require("at" not in record or text(record["at"]), "Use an ISO timestamp with a time zone.")
    at = datetime.fromisoformat(record.get("at", now()).replace("Z", "+00:00"))
    require(at.tzinfo, "Include a time zone.")
    record["at"] = at.astimezone(timezone.utc).isoformat()
    db.execute("INSERT INTO records VALUES(?,?,?,?,?,?,?)",
               (key, kind, record["at"], record["title"], parent_id, digest, json.dumps(record)))
    db.executemany("INSERT INTO record_goals VALUES(?,?,?)", [(key, g, r) for g, r in goals.items()])
    db.executemany("INSERT INTO record_topics VALUES(?,?)", [(key, t) for t in topics])
    return record


def write(db, home, args):
    return save(db, home, args) if args.command == "save" else edit_goal(db, home, args)
