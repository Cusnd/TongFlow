"""Transactional edits to the learner's index. No code here reads a lesson body."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def rows(db, sql, args=()):
    return [dict(row) for row in db.execute(sql, args)]


def has_teaching(db):
    return db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='teachings'").fetchone() is not None


def strings(value, label, allow_empty=False):
    if (not isinstance(value, list) or (not value and not allow_empty)
            or any(not isinstance(x, str) or not x.strip() for x in value)):
        raise ValueError(f"{label} must be an array of strings.")
    return list(dict.fromkeys(value))


def require_topic(db, key):
    row = db.execute("SELECT * FROM topics WHERE id=?", (key,)).fetchone()
    if not row:
        raise ValueError(f"Unknown topic ID {key!r}. Check it with find or tree.")
    return dict(row)


def lineage(db, key):
    path = []
    seen = set()
    while key is not None:
        if key in seen:
            raise ValueError(f"The topic tree contains a cycle involving {key}.")
        node = require_topic(db, key)
        path.append(node)
        seen.add(key)
        key = node["parent"]
    return path[::-1]


def topic(db, x):
    key = x["id"]
    if not re.fullmatch(r"[\w.-]+", key):
        raise ValueError("Topic IDs may contain letters, digits, hyphens, underscores and periods.")
    if x["op"] == "topic":
        db.execute("INSERT INTO topics VALUES(?,?,?)", (key, x["name"], x.get("parent")))
        old_aliases = []
    else:
        old = require_topic(db, key)
        old_aliases = [r[0] for r in db.execute("SELECT name FROM aliases WHERE topic=?", (key,))]
        name = x.get("name", old["name"])
        if name != old["name"]:
            old_aliases.append(old["name"])
        db.execute("UPDATE topics SET name=?,parent=? WHERE id=?",
                   (name, x.get("parent", old["parent"]), key))
    lineage(db, key)
    aliases = strings(x.get("aliases", old_aliases), "aliases", True)
    db.execute("DELETE FROM aliases WHERE topic=?", (key,))
    db.executemany("INSERT INTO aliases VALUES(?,?)", [(key, a) for a in aliases])
    return key


def remove_or_merge(db, x):
    old = x["id"]
    node = require_topic(db, old)
    if x["op"] == "remove":
        # Keep children. A node with evidence, artifacts or links needs an explicit decision.
        if db.execute("SELECT 1 FROM relations WHERE src=? OR dst=?", (old, old)).fetchone():
            raise ValueError("The topic is still referenced. Remove its links or merge it first.")
        db.execute("UPDATE topics SET parent=? WHERE parent=?", (node["parent"], old))
        db.execute("DELETE FROM topics WHERE id=?", (old,))  # FK protects events and artifacts.
        return old

    target = x["into"]
    if old in {n["id"] for n in lineage(db, target)}:
        raise ValueError("Cannot merge a topic into itself or one of its descendants.")
    db.execute("UPDATE topics SET parent=? WHERE parent=?", (target, old))
    db.execute("INSERT OR IGNORE INTO aliases VALUES(?,?)", (target, node["name"]))
    db.execute("INSERT OR IGNORE INTO aliases SELECT ?,name FROM aliases WHERE topic=?", (target, old))
    entities = ["event", "artifact"]
    if has_teaching(db):
        entities.append("teaching")
    for field in entities:
        table = field + "_topics"
        db.execute(f"INSERT OR IGNORE INTO {table} SELECT {field},? FROM {table} WHERE topic=?",
                   (target, old))
        db.execute(f"DELETE FROM {table} WHERE topic=?", (old,))
    links = rows(db, "SELECT * FROM relations WHERE src=? OR dst=?", (old, old))
    for link in links:
        src, dst = (target if link[k] == old else link[k] for k in ("src", "dst"))
        if src != dst:
            db.execute("INSERT OR IGNORE INTO relations VALUES(?,?,?)", (src, link["kind"], dst))
    db.execute("DELETE FROM topics WHERE id=?", (old,))
    return target


def tag(db, entity, key, topics, allow_empty=False):
    if entity not in ("event", "artifact", "teaching"):
        raise ValueError("entity must be event, artifact or teaching.")
    if entity == "teaching" and not has_teaching(db):
        raise ValueError("No teaching records in this library.")
    if not db.execute(f"SELECT 1 FROM {entity}s WHERE id=?", (key,)).fetchone():
        raise ValueError(f"Unknown {entity} ID {key!r}.")
    values = strings(topics, "topics", allow_empty)
    for value in values:
        require_topic(db, value)
    db.execute(f"DELETE FROM {entity}_topics WHERE {entity}=?", (key,))
    db.executemany(f"INSERT INTO {entity}_topics VALUES(?,?)", [(key, v) for v in values])
    return key


def recorded_at(x):
    when = x.get("at", now())
    if "at" in x:
        timestamp = datetime.fromisoformat(when.replace("Z", "+00:00"))
        if timestamp.tzinfo is None:
            raise ValueError("at must include a time zone.")
        when = timestamp.astimezone(timezone.utc).isoformat(timespec="seconds")
    return when


def teaching(db, x):
    # Individual statements keep setup inside the existing apply transaction.
    # No read or unrelated edit upgrades a library or infers past instruction.
    if not has_teaching(db):
        db.execute("""CREATE TABLE teachings (
            id INTEGER PRIMARY KEY,
            at TEXT NOT NULL,
            subject TEXT NOT NULL,
            depth TEXT NOT NULL,
            ref TEXT,
            supersedes INTEGER UNIQUE REFERENCES teachings(id)
        )""")
        db.execute("""CREATE TABLE teaching_topics (
            teaching INTEGER NOT NULL REFERENCES teachings(id),
            topic TEXT NOT NULL REFERENCES topics(id),
            PRIMARY KEY(teaching, topic)
        )""")
        db.execute("CREATE INDEX teaching_by_topic ON teaching_topics(topic)")
    previous = x.get("supersedes")
    if previous is not None:
        old = db.execute("SELECT at,ref FROM teachings WHERE id=?", (previous,)).fetchone() if type(previous) is int else None
        if not old:
            raise ValueError("Expected an existing teaching ID to correct.")
        # A correction describes the original lesson, not a new encounter.
        topics = [r[0] for r in db.execute("SELECT topic FROM teaching_topics WHERE teaching=?", (previous,))]
        x = {"at": old["at"], "ref": old["ref"], "topics": topics, **x}
    cur = db.execute("INSERT INTO teachings(at,subject,depth,ref,supersedes) VALUES(?,?,?,?,?)",
                     (recorded_at(x), x["subject"], x["depth"], x.get("ref"), previous))
    return tag(db, "teaching", cur.lastrowid, x.get("topics", []), allow_empty=True)


def event(db, x):
    when = recorded_at(x)
    previous = x.get("supersedes")
    if previous is not None and not db.execute("SELECT 1 FROM events WHERE id=?", (previous,)).fetchone():
        raise ValueError("The record to supersede does not exist.")
    # text is stored exactly as received, including newlines and whitespace.
    cur = db.execute("INSERT INTO events(at,kind,text,context,supersedes) VALUES(?,?,?,?,?)",
                     (when, x["kind"], x["text"], x.get("context"), previous))
    return tag(db, "event", cur.lastrowid, x["topics"], x["kind"] in ("preference", "goal"))


def local_resource(value, library, template=False):
    if not template and urlsplit(value).scheme.lower() in ("http", "https"):
        return value
    path = Path(value).expanduser()
    if not path.is_absolute():
        raise ValueError("Use absolute paths for local templates and original sources.")
    path = path.resolve()
    if path.is_relative_to(library) or library.is_relative_to(path) or not path.exists():
        raise ValueError("The resource must exist and be separate from the study materials directory.")
    return str(path)


def resource(db, x, library):
    is_format = x["op"] == "format"
    table = "formats" if is_format else "sources"
    previous = db.execute(f"SELECT * FROM {table} WHERE name=?", (x["name"],)).fetchone()
    data = dict(previous) if previous else {"enabled": True}
    data.update(x)
    if "enabled" in x and not isinstance(x["enabled"], bool):
        raise ValueError("enabled must be a boolean.")
    if is_format:
        template = data.get("template")
        if template and (not previous or "template" in x):
            template = local_resource(template, library, template=True)
        db.execute("""INSERT INTO formats VALUES(?,?,?,?,?) ON CONFLICT(name) DO UPDATE SET
                     basis=excluded.basis,guidance=excluded.guidance,template=excluded.template,
                     enabled=excluded.enabled""",
                   (data["name"], data["basis"], data["guidance"], template, data["enabled"]))
    else:
        ref = data["ref"]
        if not previous or "ref" in x:
            ref = local_resource(ref, library)
        db.execute("""INSERT INTO sources VALUES(?,?,?) ON CONFLICT(name) DO UPDATE SET
                      ref=excluded.ref,enabled=excluded.enabled""", (data["name"], ref, data["enabled"]))
    return data["name"]


def artifact(db, x, library):
    key = x["id"]
    old = db.execute("SELECT * FROM artifacts WHERE id=?", (key,)).fetchone()
    if bool(old) != (x["op"] == "revise"):
        raise ValueError("Use artifact for new materials. To update an existing artifact, use revise with its original ID.")
    data = dict(old) if old else {}
    data.update(x)
    if not db.execute("SELECT 1 FROM formats WHERE name=? AND enabled=1", (data["format"],)).fetchone():
        raise ValueError("Choose an enabled format.")
    rel = Path(data["path"])
    path = (library / rel).resolve()
    if rel.anchor or ".." in rel.parts or not path.is_relative_to(library) or not path.is_file():
        raise ValueError("path must be relative to the library directory and point to a completed file.")
    stamp = now()
    db.execute("""INSERT INTO artifacts VALUES(?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET
                  title=excluded.title,path=excluded.path,format=excluded.format,updated=excluded.updated""",
               (key, data["title"], path.relative_to(library).as_posix(), data["format"],
                data.get("created", stamp), stamp))
    if not old or "topics" in x:
        tag(db, "artifact", key, x["topics"])
    events = x.get("events", [])
    if not isinstance(events, list) or any(type(a) is not int for a in events):
        raise ValueError("events must be an array of learning record IDs.")
    db.executemany("INSERT OR IGNORE INTO artifact_events VALUES(?,?)", [(key, i) for i in events])
    return key


# A small explicit vocabulary prevents silent typos or accidental document-body fields.
FIELDS = {
    "topic": "id name parent aliases", "edit": "id name parent aliases",
    "remove": "id", "merge": "id into", "retag": "entity id topics",
    "link": "src kind dst", "unlink": "src kind dst",
    "event": "kind text context topics at supersedes",
    "teaching": "subject depth topics at ref supersedes",
    "format": "name basis guidance template enabled", "source": "name ref enabled",
    "artifact": "id title path format topics events", "revise": "id title path format topics events",
}


def change(db, x, library):
    if not isinstance(x, dict) or x.get("op") not in FIELDS:
        raise ValueError(f"Unknown operation. Supported operations include {', '.join(FIELDS)}.")
    op = x["op"]
    extra = set(x) - {"op"} - set(FIELDS[op].split())
    if extra:
        raise ValueError(f"{op} does not accept fields {sorted(extra)}.")
    for k, v in x.items():
        if k in ("events", "topics", "aliases", "enabled", "supersedes"):
            continue
        if (k in ("parent", "template") and v is None) or (op == "retag" and k == "id"):
            continue
        if not isinstance(v, str) or not v.strip():
            raise ValueError(f"{k} must be a nonempty string.")
    if op in ("topic", "edit"):
        return topic(db, x)
    if op in ("remove", "merge"):
        return remove_or_merge(db, x)
    if op in ("link", "unlink"):
        sql = ("INSERT OR IGNORE INTO relations VALUES(?,?,?)" if op == "link"
               else "DELETE FROM relations WHERE src=? AND kind=? AND dst=?")
        if x["src"] == x["dst"]:
            raise ValueError("A topic cannot link to itself.")
        db.execute(sql, (x["src"], x["kind"], x["dst"]))
        return x["src"]
    if op == "retag":
        return tag(db, x["entity"], x["id"], x["topics"], allow_empty=x["entity"] == "teaching")
    if op == "teaching":
        return teaching(db, x)
    if op == "event":
        return event(db, x)
    if op in ("format", "source"):
        return resource(db, x, library)
    return artifact(db, x, library)


def apply(db, ops, library, key=None):
    if not isinstance(ops, list) or not ops:
        raise ValueError("Provide a nonempty JSON array of operations.")
    if key:
        digest = hashlib.sha256(json.dumps(ops, sort_keys=True).encode()).hexdigest()
        saved = db.execute("SELECT * FROM receipts WHERE key=?", (key,)).fetchone()
        if saved:
            if saved["digest"] != digest:
                raise ValueError("This batch key has already been used for different operations.")
            return {"replayed": True, "changes": json.loads(saved["result"])}
    result = []
    for i, x in enumerate(ops, 1):
        try:
            value = change(db, x, library)
            result.append({"op": x["op"], "id": value})
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError(f"Operation {i} failed. Check the field {exc}.") from exc
    if key:
        db.execute("INSERT INTO receipts VALUES(?,?,?)", (key, digest, json.dumps(result)))
    return {"changes": result}
