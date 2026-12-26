BEGIN IMMEDIATE;

CREATE TABLE IF NOT EXISTS ticket (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run TEXT UNIQUE NOT NULL,
    unit TEXT NOT NULL,
    profile TEXT NOT NULL,
    UNIQUE(id, unit, profile)
);

CREATE TABLE IF NOT EXISTS generation (
    id INTEGER PRIMARY KEY,
    unit TEXT NOT NULL,
    profile TEXT NOT NULL,
    seal TEXT NOT NULL,
    recipe TEXT NOT NULL,
    provenance TEXT NOT NULL,
    UNIQUE(id, unit, profile),
    FOREIGN KEY(id, unit, profile) REFERENCES ticket(id, unit, profile)
);

CREATE TABLE IF NOT EXISTS active (
    unit TEXT NOT NULL,
    profile TEXT NOT NULL,
    generation INTEGER NOT NULL,
    PRIMARY KEY(unit, profile),
    FOREIGN KEY(generation, unit, profile) REFERENCES generation(id, unit, profile)
);

CREATE TABLE IF NOT EXISTS dependency (
    generation INTEGER NOT NULL REFERENCES generation(id),
    file TEXT NOT NULL,
    revision TEXT NOT NULL,
    stamp TEXT NOT NULL,
    PRIMARY KEY(generation, file)
);

CREATE TABLE IF NOT EXISTS missing (
    generation INTEGER NOT NULL REFERENCES generation(id),
    ordinal INTEGER NOT NULL,
    path TEXT NOT NULL,
    errno INTEGER NOT NULL,
    PRIMARY KEY(generation, ordinal)
);

CREATE TABLE IF NOT EXISTS declaration (
    generation INTEGER NOT NULL,
    identity INTEGER NOT NULL,
    file TEXT NOT NULL,
    line INTEGER NOT NULL CHECK(line > 0),
    column_number INTEGER NOT NULL CHECK(column_number > 0),
    start INTEGER NOT NULL CHECK(start >= 0),
    end INTEGER NOT NULL CHECK(end > start),
    name TEXT NOT NULL,
    owner TEXT NOT NULL,
    PRIMARY KEY(generation, identity),
    FOREIGN KEY(generation, file) REFERENCES dependency(generation, file)
);

CREATE TABLE IF NOT EXISTS reference (
    generation INTEGER NOT NULL,
    identity INTEGER NOT NULL,
    file TEXT NOT NULL,
    line INTEGER NOT NULL CHECK(line > 0),
    column_number INTEGER NOT NULL CHECK(column_number > 0),
    start INTEGER NOT NULL CHECK(start >= 0),
    end INTEGER NOT NULL CHECK(end > start),
    access TEXT NOT NULL CHECK(access IN ('R','W','RW')),
    PRIMARY KEY(generation, file, start, end, identity),
    FOREIGN KEY(generation, identity) REFERENCES declaration(generation, identity),
    FOREIGN KEY(generation, file) REFERENCES dependency(generation, file)
);

CREATE INDEX IF NOT EXISTS declaration_position ON declaration(generation, file, line, column_number);
CREATE INDEX IF NOT EXISTS reference_position ON reference(generation, file, line, column_number);
CREATE INDEX IF NOT EXISTS reference_target ON reference(generation, identity, file, start);

PRAGMA user_version = 17;
COMMIT;
