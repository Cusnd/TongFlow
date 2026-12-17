-- One Test library can serve unrelated goals. Topic IDs are external references.
CREATE TABLE goals (
    id TEXT PRIMARY KEY NOT NULL,
    state TEXT NOT NULL CHECK (state IN ('active','paused','completed','deleted'))
);
CREATE TABLE versions (
    goal TEXT REFERENCES goals(id),
    revision TEXT NOT NULL,
    state TEXT NOT NULL,
    at TEXT NOT NULL,
    text TEXT NOT NULL,
    PRIMARY KEY(goal, revision)
);
CREATE TABLE records (
    id TEXT PRIMARY KEY NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('eval','exam','attempt','grade')),
    at TEXT NOT NULL,
    title TEXT NOT NULL,
    parent TEXT REFERENCES records(id),
    digest TEXT NOT NULL,
    data TEXT NOT NULL
);
CREATE INDEX chronology ON records(at);
CREATE INDEX by_parent ON records(parent);
CREATE TABLE record_goals (
    record TEXT REFERENCES records(id),
    goal TEXT NOT NULL,
    revision TEXT NOT NULL,
    PRIMARY KEY(goal,record),
    FOREIGN KEY(goal,revision) REFERENCES versions(goal,revision)
);
CREATE TABLE record_topics (
    record TEXT REFERENCES records(id),
    topic TEXT NOT NULL,
    PRIMARY KEY(topic,record)
);
PRAGMA application_id = 0x54464C57;
PRAGMA user_version = 1;
