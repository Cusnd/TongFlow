-- Events contain only learner statements. The optional teaching tables are added
-- by store.py on the first teaching write, including for existing v1 libraries.
CREATE TABLE topics (
    id TEXT PRIMARY KEY NOT NULL,
    name TEXT NOT NULL UNIQUE,
    parent TEXT REFERENCES topics(id)
);
CREATE INDEX children ON topics(parent);
CREATE TABLE aliases (
    topic TEXT REFERENCES topics(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    PRIMARY KEY(topic, name)
);
CREATE TABLE relations (
    src TEXT REFERENCES topics(id) ON DELETE CASCADE,
    kind TEXT NOT NULL CHECK(kind IN ('prerequisite', 'related', 'applied_in')),
    dst TEXT REFERENCES topics(id) ON DELETE CASCADE,
    PRIMARY KEY(src, kind, dst),
    CHECK(src <> dst)
);
CREATE TABLE events (
    id INTEGER PRIMARY KEY,
    at TEXT NOT NULL,
    kind TEXT NOT NULL CHECK(kind IN (
        'question','reasoning','answer','feedback','correction','self_report','goal','preference'
    )),
    text TEXT NOT NULL,
    context TEXT,
    supersedes INTEGER UNIQUE REFERENCES events(id)
);
CREATE TABLE event_topics (
    event INTEGER REFERENCES events(id),
    topic TEXT REFERENCES topics(id),
    PRIMARY KEY(event, topic)
);
CREATE INDEX by_topic ON event_topics(topic);
CREATE TABLE formats (
    name TEXT NOT NULL PRIMARY KEY,
    basis TEXT NOT NULL CHECK(basis IN ('provided','approved','used')),
    guidance TEXT NOT NULL,
    template TEXT,
    enabled INTEGER NOT NULL CHECK(enabled IN (0,1))
);
CREATE TABLE sources (
    name TEXT NOT NULL PRIMARY KEY,
    ref TEXT NOT NULL,
    enabled INTEGER NOT NULL CHECK(enabled IN (0,1))
);
CREATE TABLE artifacts (
    id TEXT NOT NULL PRIMARY KEY,
    title TEXT NOT NULL,
    path TEXT NOT NULL UNIQUE,
    format TEXT NOT NULL REFERENCES formats(name),
    created TEXT NOT NULL,
    updated TEXT NOT NULL
);
CREATE TABLE artifact_topics (
    artifact TEXT REFERENCES artifacts(id),
    topic TEXT REFERENCES topics(id),
    PRIMARY KEY(artifact, topic)
);
CREATE INDEX archives_by_topic ON artifact_topics(topic);
CREATE TABLE artifact_events (
    artifact TEXT REFERENCES artifacts(id),
    event INTEGER REFERENCES events(id),
    PRIMARY KEY(artifact, event)
);
CREATE TABLE receipts (
    key TEXT NOT NULL PRIMARY KEY,
    digest TEXT NOT NULL,
    result TEXT NOT NULL
);
PRAGMA user_version = 1;
