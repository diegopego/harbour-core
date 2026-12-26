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

CREATE TABLE IF NOT EXISTS scope (
    generation INTEGER NOT NULL REFERENCES generation(id),
    identity INTEGER NOT NULL,
    parent INTEGER,
    category TEXT NOT NULL,
    name TEXT NOT NULL,
    static INTEGER CHECK(static IN (0,1)),
    visibility TEXT CHECK(visibility IN ('static','public','init','exit')),
    file TEXT,
    line INTEGER,
    column_number INTEGER,
    start INTEGER,
    end INTEGER,
    PRIMARY KEY(generation, identity),
    FOREIGN KEY(generation, parent) REFERENCES scope(generation, identity),
    FOREIGN KEY(generation, file) REFERENCES dependency(generation, file)
);
CREATE INDEX IF NOT EXISTS scope_position ON scope(generation, file, line, column_number);
CREATE INDEX IF NOT EXISTS scope_name ON scope(generation, name);

CREATE TABLE IF NOT EXISTS invocation (
    generation INTEGER NOT NULL,
    file TEXT NOT NULL,
    line INTEGER NOT NULL,
    column_number INTEGER NOT NULL,
    start INTEGER NOT NULL,
    end INTEGER NOT NULL,
    owner_id INTEGER NOT NULL,
    target INTEGER,
    name TEXT NOT NULL,
    kind TEXT NOT NULL CHECK(kind IN ('call','function_ref')),
    symbol INTEGER NOT NULL,
    events INTEGER NOT NULL CHECK(events > 0),
    deferred INTEGER NOT NULL CHECK(deferred IN (0,1)),
    local_entry INTEGER NOT NULL CHECK(local_entry IN (0,1)),
    PRIMARY KEY(generation, file, start, end),
    FOREIGN KEY(generation, owner_id) REFERENCES scope(generation, identity),
    FOREIGN KEY(generation, target) REFERENCES scope(generation, identity),
    FOREIGN KEY(generation, file) REFERENCES dependency(generation, file)
);
CREATE INDEX IF NOT EXISTS invocation_position ON invocation(generation, file, line, column_number);
CREATE INDEX IF NOT EXISTS invocation_owner ON invocation(generation, owner_id, file, start);
CREATE INDEX IF NOT EXISTS invocation_target ON invocation(generation, target, file, start);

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
    owner_id INTEGER NOT NULL,
    category TEXT NOT NULL CHECK(category IN ('PARAMETER','LOCAL','BLOCK_PARAMETER','MODULE_STATIC','FUNCTION_STATIC')),
    initialization INTEGER CHECK(initialization > 0),
    PRIMARY KEY(generation, identity),
    FOREIGN KEY(generation, owner_id) REFERENCES scope(generation, identity),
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
    owner_id INTEGER NOT NULL,
    captures TEXT NOT NULL,
    access TEXT NOT NULL CHECK(access IN ('R','W','RW','A','U')),
    events TEXT NOT NULL,
    native_events TEXT NOT NULL,
    PRIMARY KEY(generation, file, start, end, identity),
    FOREIGN KEY(generation, owner_id) REFERENCES scope(generation, identity),
    FOREIGN KEY(generation, identity) REFERENCES declaration(generation, identity),
    FOREIGN KEY(generation, file) REFERENCES dependency(generation, file)
);

CREATE INDEX IF NOT EXISTS declaration_position ON declaration(generation, file, line, column_number);
CREATE INDEX IF NOT EXISTS reference_position ON reference(generation, file, line, column_number);
CREATE INDEX IF NOT EXISTS reference_target ON reference(generation, identity, file, start);

CREATE TABLE IF NOT EXISTS position_gap (
    generation INTEGER NOT NULL,
    file TEXT NOT NULL,
    line INTEGER NOT NULL CHECK(line > 0),
    column_number INTEGER NOT NULL CHECK(column_number > 0),
    start INTEGER NOT NULL CHECK(start >= 0),
    end INTEGER NOT NULL CHECK(end > start),
    reason TEXT NOT NULL,
    PRIMARY KEY(generation, file, start, end, reason),
    FOREIGN KEY(generation, file) REFERENCES dependency(generation, file)
);
CREATE INDEX IF NOT EXISTS gap_position ON position_gap(generation, file, line, column_number);

CREATE TABLE IF NOT EXISTS capture (
    generation INTEGER NOT NULL,
    identity INTEGER NOT NULL,
    holder INTEGER NOT NULL,
    target INTEGER NOT NULL,
    slot INTEGER NOT NULL CHECK(slot < 0),
    emitted_slot INTEGER CHECK(emitted_slot > 0),
    PRIMARY KEY(generation, identity),
    FOREIGN KEY(generation, holder) REFERENCES scope(generation, identity),
    FOREIGN KEY(generation, target) REFERENCES declaration(generation, identity)
);
CREATE INDEX IF NOT EXISTS capture_holder ON capture(generation, holder);
CREATE INDEX IF NOT EXISTS capture_target ON capture(generation, target);

PRAGMA user_version = 200;
COMMIT;
