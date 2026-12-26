CREATE TABLE IF NOT EXISTS project_schema (
    version INTEGER PRIMARY KEY CHECK(version=1),
    namespace TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS project_run (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project TEXT NOT NULL,
    view TEXT NOT NULL,
    manifest TEXT NOT NULL,
    context TEXT NOT NULL,
    UNIQUE(id, project, view)
);

CREATE TABLE IF NOT EXISTS project_snapshot (
    id INTEGER PRIMARY KEY REFERENCES project_run(id),
    seal TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS project_head (
    project TEXT NOT NULL,
    view TEXT NOT NULL,
    snapshot INTEGER NOT NULL REFERENCES project_snapshot(id),
    PRIMARY KEY(project, view),
    FOREIGN KEY(snapshot, project, view) REFERENCES project_run(id, project, view)
);

CREATE TABLE IF NOT EXISTS project_member (
    snapshot INTEGER NOT NULL REFERENCES project_snapshot(id),
    unit TEXT NOT NULL,
    profile TEXT NOT NULL,
    generation INTEGER,
    diagnostic TEXT,
    PRIMARY KEY(snapshot, unit),
    CHECK((generation IS NULL) <> (diagnostic IS NULL)),
    FOREIGN KEY(generation, unit, profile) REFERENCES generation(id, unit, profile)
);

CREATE TABLE IF NOT EXISTS build_evidence (
    id TEXT PRIMARY KEY,
    snapshot INTEGER NOT NULL REFERENCES project_snapshot(id),
    generation INTEGER REFERENCES generation(id),
    kind TEXT NOT NULL CHECK(kind IN ('make','native')),
    payload TEXT NOT NULL,
    inputs TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS project_member_generation ON project_member(snapshot,generation);
CREATE INDEX IF NOT EXISTS invocation_name ON invocation(generation,name);
CREATE INDEX IF NOT EXISTS dependency_file ON dependency(file,generation);
CREATE INDEX IF NOT EXISTS missing_path ON missing(path,generation);
