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


def strings(value, label, allow_empty=False):
    if (not isinstance(value, list) or (not value and not allow_empty)
            or any(not isinstance(x, str) or not x.strip() for x in value)):
        raise ValueError(f"{label} 应为字符串数组")
    return list(dict.fromkeys(value))


def require_topic(db, key):
    row = db.execute("SELECT * FROM topics WHERE id=?", (key,)).fetchone()
    if not row:
        raise ValueError(f"未知主题 ID {key!r}，请先用 find 或 tree 确认")
    return dict(row)


def lineage(db, key):
    path = []
    seen = set()
    while key is not None:
        if key in seen:
            raise ValueError(f"知识树出现循环，涉及 {key}")
        node = require_topic(db, key)
        path.append(node)
        seen.add(key)
        key = node["parent"]
    return path[::-1]


def topic(db, x):
    key = x["id"]
    if not re.fullmatch(r"[\w.-]+", key):
        raise ValueError("主题 ID 请使用文字、数字、横线、下划线或点")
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
            raise ValueError("主题有关联，先解除或合并")
        db.execute("UPDATE topics SET parent=? WHERE parent=?", (node["parent"], old))
        db.execute("DELETE FROM topics WHERE id=?", (old,))  # FK protects events and artifacts.
        return old

    target = x["into"]
    if old in {n["id"] for n in lineage(db, target)}:
        raise ValueError("不能合并到自己或自己的后代")
    db.execute("UPDATE topics SET parent=? WHERE parent=?", (target, old))
    db.execute("INSERT OR IGNORE INTO aliases VALUES(?,?)", (target, node["name"]))
    db.execute("INSERT OR IGNORE INTO aliases SELECT ?,name FROM aliases WHERE topic=?", (target, old))
    for table, field in (("event_topics", "event"), ("artifact_topics", "artifact")):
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
    if entity not in ("event", "artifact"):
        raise ValueError("entity 应为 event 或 artifact")
    if not db.execute(f"SELECT 1 FROM {entity}s WHERE id=?", (key,)).fetchone():
        raise ValueError(f"未知 {entity} ID {key!r}")
    values = strings(topics, "topics", allow_empty)
    for value in values:
        require_topic(db, value)
    db.execute(f"DELETE FROM {entity}_topics WHERE {entity}=?", (key,))
    db.executemany(f"INSERT INTO {entity}_topics VALUES(?,?)", [(key, v) for v in values])
    return key


def event(db, x):
    when = x.get("at", now())
    if "at" in x:
        timestamp = datetime.fromisoformat(when.replace("Z", "+00:00"))
        if timestamp.tzinfo is None:
            raise ValueError("at 应包含时区")
        when = timestamp.astimezone(timezone.utc).isoformat(timespec="seconds")
    previous = x.get("supersedes")
    if previous is not None and not db.execute("SELECT 1 FROM events WHERE id=?", (previous,)).fetchone():
        raise ValueError("指定的旧记录不存在")
    # text is stored exactly as received, including newlines and whitespace.
    cur = db.execute("INSERT INTO events(at,kind,text,context,supersedes) VALUES(?,?,?,?,?)",
                     (when, x["kind"], x["text"], x.get("context"), previous))
    return tag(db, "event", cur.lastrowid, x["topics"], x["kind"] in ("preference", "goal"))


def local_resource(value, library, template=False):
    if not template and urlsplit(value).scheme.lower() in ("http", "https"):
        return value
    path = Path(value).expanduser()
    if not path.is_absolute():
        raise ValueError("本地模板和原始资料请提供绝对路径")
    path = path.resolve()
    if path.is_relative_to(library) or library.is_relative_to(path) or not path.exists():
        raise ValueError("资源必须存在且与教学成品目录分离")
    return str(path)


def resource(db, x, library):
    is_format = x["op"] == "format"
    table = "formats" if is_format else "sources"
    previous = db.execute(f"SELECT * FROM {table} WHERE name=?", (x["name"],)).fetchone()
    data = dict(previous) if previous else {"enabled": True}
    data.update(x)
    if "enabled" in x and not isinstance(x["enabled"], bool):
        raise ValueError("enabled 应为布尔值")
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
        raise ValueError("artifact 仅新增成品，修改已有成品请用 revise 和原 ID")
    data = dict(old) if old else {}
    data.update(x)
    if not db.execute("SELECT 1 FROM formats WHERE name=? AND enabled=1", (data["format"],)).fetchone():
        raise ValueError("请使用已启用的教学形式")
    rel = Path(data["path"])
    path = (library / rel).resolve()
    if rel.anchor or ".." in rel.parts or not path.is_relative_to(library) or not path.is_file():
        raise ValueError("path 应为 library 下已完成文件的相对路径")
    stamp = now()
    db.execute("""INSERT INTO artifacts VALUES(?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET
                  title=excluded.title,path=excluded.path,format=excluded.format,updated=excluded.updated""",
               (key, data["title"], path.relative_to(library).as_posix(), data["format"],
                data.get("created", stamp), stamp))
    if not old or "topics" in x:
        tag(db, "artifact", key, x["topics"])
    events = x.get("events", [])
    if not isinstance(events, list) or any(type(a) is not int for a in events):
        raise ValueError("events 应为学习记录 ID 数组")
    db.executemany("INSERT OR IGNORE INTO artifact_events VALUES(?,?)", [(key, i) for i in events])
    return key


# A small explicit vocabulary prevents silent typos or accidental document-body fields.
FIELDS = {
    "topic": "id name parent aliases", "edit": "id name parent aliases",
    "remove": "id", "merge": "id into", "retag": "entity id topics",
    "link": "src kind dst", "unlink": "src kind dst",
    "event": "kind text context topics at supersedes",
    "format": "name basis guidance template enabled", "source": "name ref enabled",
    "artifact": "id title path format topics events", "revise": "id title path format topics events",
}


def change(db, x, library):
    if not isinstance(x, dict) or x.get("op") not in FIELDS:
        raise ValueError(f"未知操作，支持 {', '.join(FIELDS)}")
    op = x["op"]
    extra = set(x) - {"op"} - set(FIELDS[op].split())
    if extra:
        raise ValueError(f"{op} 不接受字段 {sorted(extra)}")
    for k, v in x.items():
        if k in ("events", "topics", "aliases", "enabled", "supersedes"):
            continue
        if (k in ("parent", "template") and v is None) or (op == "retag" and k == "id"):
            continue
        if not isinstance(v, str) or not v.strip():
            raise ValueError(f"{k} 应为非空字符串")
    if op in ("topic", "edit"):
        return topic(db, x)
    if op in ("remove", "merge"):
        return remove_or_merge(db, x)
    if op in ("link", "unlink"):
        sql = ("INSERT OR IGNORE INTO relations VALUES(?,?,?)" if op == "link"
               else "DELETE FROM relations WHERE src=? AND kind=? AND dst=?")
        if x["src"] == x["dst"]:
            raise ValueError("不支持主题与自身关联")
        db.execute(sql, (x["src"], x["kind"], x["dst"]))
        return x["src"]
    if op == "retag":
        return tag(db, x["entity"], x["id"], x["topics"])
    if op == "event":
        return event(db, x)
    if op in ("format", "source"):
        return resource(db, x, library)
    return artifact(db, x, library)


def apply(db, ops, library, key=None):
    if not isinstance(ops, list) or not ops:
        raise ValueError("输入应为非空 JSON 操作数组")
    if key:
        digest = hashlib.sha256(json.dumps(ops, sort_keys=True).encode()).hexdigest()
        saved = db.execute("SELECT * FROM receipts WHERE key=?", (key,)).fetchone()
        if saved:
            if saved["digest"] != digest:
                raise ValueError("同一批次 key 已用于不同操作")
            return {"replayed": True, "changes": json.loads(saved["result"])}
    result = []
    for i, x in enumerate(ops, 1):
        try:
            value = change(db, x, library)
            result.append({"op": x["op"], "id": value})
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError(f"第 {i} 项操作失败，检查字段 {exc}") from exc
    if key:
        db.execute("INSERT INTO receipts VALUES(?,?,?)", (key, digest, json.dumps(result)))
    return {"changes": result}
