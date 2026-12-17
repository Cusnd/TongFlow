"""Bounded, topic-aware retrieval. Only query SQLite, never crawl the archive."""
from collections import defaultdict
from store import has_teaching, rows, lineage


def marks(values):
    return ",".join("?" for _ in values) or "NULL"


def resources(db):
    return {
        "formats": rows(db, "SELECT name,basis,guidance,template FROM formats WHERE enabled=1"),
        "sources": rows(db, "SELECT name,ref FROM sources WHERE enabled=1"),
    }


def decorate(db, records, entity):
    for row in records:
        key = row["id"]
        if entity == "topic":
            row["aliases"] = [r[0] for r in db.execute(
                "SELECT name FROM aliases WHERE topic=?", (key,))]
        else:
            row["topics"] = [r[0] for r in db.execute(
                f"SELECT topic FROM {entity}_topics WHERE {entity}=?", (key,))]
            if entity == "artifact":
                row["events"] = [r[0] for r in db.execute(
                    "SELECT event FROM artifact_events WHERE artifact=?", (key,))]
    return records


def tree(db, key=None):
    if key is None:
        records = rows(db, "SELECT * FROM topics ORDER BY rowid")
    else:
        lineage(db, key)
        records = rows(db, """WITH RECURSIVE branch AS (
            SELECT * FROM topics WHERE id=? UNION ALL
            SELECT t.* FROM topics t JOIN branch b ON t.parent=b.id)
            SELECT * FROM branch""", (key,))
    return decorate(db, records, "topic")


def find(db, query, limit, topics_only=False):
    needle = query.strip().casefold()
    if not needle:
        raise ValueError("Enter a search term.")
    db.create_function("hit", 1, lambda s: int(needle in (s or "").casefold()))
    topics = rows(db, """SELECT * FROM topics t WHERE hit(t.id) OR hit(t.name)
        OR EXISTS (SELECT 1 FROM aliases a WHERE a.topic=t.id AND hit(a.name)) LIMIT ?""", (limit,))
    if topics_only:
        return {"topics": decorate(db, topics, "topic")}
    events = rows(db, """SELECT e.*, (SELECT id FROM events n WHERE n.supersedes=e.id) AS replaced_by
        FROM events e WHERE hit(e.text) OR hit(e.context) ORDER BY at DESC,id DESC LIMIT ?""", (limit,))
    artifacts = rows(db, """SELECT * FROM artifacts WHERE hit(id) OR hit(title)
        ORDER BY updated DESC,rowid DESC LIMIT ?""", (limit,))
    teaching = rows(db, """SELECT t.*, (SELECT id FROM teachings n WHERE n.supersedes=t.id) AS replaced_by
        FROM teachings t WHERE hit(subject) OR hit(depth) OR hit(ref)
        ORDER BY at DESC,id DESC LIMIT ?""", (limit,)) if has_teaching(db) else []
    return {"topics": decorate(db, topics, "topic"), "events": decorate(db, events, "event"),
            "teaching": decorate(db, teaching, "teaching"),
            "artifacts": decorate(db, artifacts, "artifact")}


def legacy_preferences(db):
    records = rows(db, """SELECT * FROM events e WHERE e.kind='preference'
        AND NOT EXISTS (SELECT 1 FROM events n WHERE n.supersedes=e.id)
        ORDER BY at DESC, id DESC""")
    return decorate(db, records, "event")


def current_teaching(db, limit, keys=()):
    if not has_teaching(db):
        return []
    fields = "t.*" if keys else "t.id,t.at,t.subject"
    scope = f"AND t.id IN (SELECT teaching FROM teaching_topics WHERE topic IN ({marks(keys)}))" if keys else ""
    items = rows(db, f"""SELECT {fields} FROM teachings t
        WHERE NOT EXISTS (SELECT 1 FROM teachings n WHERE n.supersedes=t.id) {scope}
        ORDER BY t.at DESC,t.id DESC LIMIT ?""", (*keys, limit))
    return decorate(db, items, "teaching")


def context(db, keys, limit, legacy=False):
    keys = list(dict.fromkeys(keys))
    paths = [lineage(db, key) for key in keys]
    ancestors = list(dict.fromkeys(n["id"] for path in paths for n in path))
    links = rows(db, f"""SELECT * FROM relations
        WHERE src IN ({marks(keys)}) OR dst IN ({marks(keys)}) LIMIT ?""", (*keys, *keys, limit * 2))
    extras = sorted({link[col] for link in links for col in ("src", "dst")} - set(ancestors))
    children = rows(db, f"SELECT id,name,parent FROM topics WHERE parent IN ({marks(keys)}) LIMIT ?",
                    (*keys, limit * 2))

    # Give durable learner statements their own space, independent of recent questions.
    def evidence(ids, preferences=False):
        match = f"e.id IN (SELECT event FROM event_topics WHERE topic IN ({marks(ids)}))"
        if preferences:
            match = f"({match} OR NOT EXISTS (SELECT 1 FROM event_topics t WHERE t.event=e.id))"
        values = rows(db, f"""SELECT * FROM events e WHERE {match}
            AND e.kind {'IN' if preferences else 'NOT IN'} ('goal','preference')
            AND (? OR e.kind!='preference')
            AND NOT EXISTS (SELECT 1 FROM events n WHERE n.supersedes=e.id)
            ORDER BY at DESC, id DESC LIMIT ?""", (*ids, legacy, limit))
        return decorate(db, values, "event")

    artifacts = rows(db, f"""SELECT * FROM artifacts WHERE id IN
        (SELECT artifact FROM artifact_topics WHERE topic IN ({marks(keys)}))
        ORDER BY updated DESC,rowid DESC LIMIT ?""", (*keys, limit))
    return {
        **outline(db),
        "paths": [[n["id"] for n in path] for path in paths],
        "topics": decorate(db, rows(db, f"SELECT * FROM topics WHERE id IN ({marks(ancestors + extras)})",
                                    ancestors + extras), "topic"),
        "children": children, "links": links,
        ("goals_and_preferences" if legacy else "goals"): evidence(ancestors, True),
        "direct": evidence(keys),
        "teaching": current_teaching(db, limit, keys),
        "artifacts": decorate(db, artifacts, "artifact"),
        **resources(db),
    }


def outline(db):
    """Preview the whole forest, folding deep levels only when it outgrows the preview."""
    children = defaultdict(list)
    labels = {}
    for row in db.execute("""SELECT t.*,
            (SELECT group_concat(name,' / ') FROM aliases WHERE topic=t.id) AS aliases,
            (SELECT count(*) FROM event_topics WHERE topic=t.id) AS n
            FROM topics t ORDER BY t.rowid"""):
        key = row["id"]
        children[row["parent"]].append(key)
        alias = f' ({row["aliases"]})' if row["aliases"] else ''
        labels[key] = f'{key} {row["name"]}{alias} [{row["n"]}]'
    # Add complete levels together so a large first branch cannot hide another root.
    level = children[None]
    budget, depth = 12000, 0
    while level:
        cost = sum(len(labels[k]) + 2 * depth + 4 for k in level)
        if depth and cost > budget:
            break
        budget -= cost
        depth += 1
        level = [c for k in level for c in children[k]]
    lines = []
    pending = [(k, 1) for k in reversed(children[None])]
    while pending:
        key, d = pending.pop()
        folded = d == depth and children[key]
        suffix = f" (+{len(children[key])})" if folded else ""
        lines.append("  " * (d - 1) + labels[key] + suffix)
        if not folded:
            pending.extend((c, d + 1) for c in reversed(children[key]))
    return {"outline": lines, "hidden_topics": len(labels) - len(lines)}


def status(db):
    recent = rows(db, """SELECT t.id,t.name,MAX(e.at) AS last_seen FROM topics t
        JOIN event_topics et ON t.id=et.topic JOIN events e ON et.event=e.id
        GROUP BY t.id ORDER BY last_seen DESC, MAX(e.id) DESC LIMIT 5""")
    count = db.execute("""SELECT COUNT(*) FROM events e WHERE kind='preference'
        AND NOT EXISTS (SELECT 1 FROM events n WHERE n.supersedes=e.id)""").fetchone()[0]
    return {**outline(db), "recent": recent, "recent_teaching": current_teaching(db, 5),
            "legacy_preference_count": count, **resources(db)}


def export(db):
    tables = ("topics", "aliases", "relations", "events", "event_topics", "formats", "sources",
              "artifacts", "artifact_topics", "artifact_events")
    if has_teaching(db):
        tables += ("teachings", "teaching_topics")
    return {"version": 1, **{table: rows(db, f"SELECT * FROM {table}") for table in tables}}
