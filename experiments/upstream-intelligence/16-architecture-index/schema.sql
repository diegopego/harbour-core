PRAGMA user_version = 1;

CREATE TABLE evidence (
    id INTEGER PRIMARY KEY,
    series INTEGER NOT NULL,
    path TEXT NOT NULL,
    schema_version INTEGER NOT NULL,
    sha256 TEXT NOT NULL CHECK(length(sha256) = 64),
    metadata TEXT NOT NULL CHECK(json_valid(metadata)),
    UNIQUE(path, sha256)
);
CREATE TABLE document (
    id INTEGER PRIMARY KEY,
    identity TEXT NOT NULL UNIQUE,
    path TEXT,
    generator TEXT
);
CREATE TABLE revision (
    document INTEGER NOT NULL REFERENCES document,
    sha256 TEXT NOT NULL CHECK(length(sha256) = 64),
    size INTEGER NOT NULL CHECK(size >= 0),
    encoding TEXT NOT NULL,
    PRIMARY KEY(document, sha256)
);
CREATE TABLE region (
    document INTEGER NOT NULL,
    sha256 TEXT NOT NULL,
    start INTEGER NOT NULL CHECK(start >= 0),
    end INTEGER NOT NULL CHECK(end >= start),
    language TEXT NOT NULL,
    PRIMARY KEY(document, sha256, start, end, language),
    FOREIGN KEY(document, sha256) REFERENCES revision
);
CREATE TABLE unit (
    id INTEGER PRIMARY KEY,
    label TEXT NOT NULL UNIQUE,
    document INTEGER REFERENCES document,
    language TEXT NOT NULL
);
CREATE TABLE profile (
    id INTEGER PRIMARY KEY,
    unit INTEGER NOT NULL REFERENCES unit,
    label TEXT NOT NULL,
    recipe TEXT NOT NULL CHECK(json_valid(recipe)),
    UNIQUE(unit, label, recipe)
);
CREATE TABLE collection (
    id INTEGER PRIMARY KEY,
    evidence INTEGER NOT NULL REFERENCES evidence,
    locator TEXT NOT NULL,
    unit INTEGER NOT NULL REFERENCES unit,
    profile INTEGER NOT NULL REFERENCES profile,
    input_revision TEXT NOT NULL,
    valid INTEGER NOT NULL CHECK(valid IN (0,1)),
    synthetic INTEGER NOT NULL CHECK(synthetic IN (0,1)),
    metadata TEXT NOT NULL CHECK(json_valid(metadata)),
    UNIQUE(evidence, locator),
    UNIQUE(id, evidence)
);
CREATE TABLE dependency (
    collection INTEGER NOT NULL REFERENCES collection,
    document INTEGER NOT NULL,
    sha256 TEXT NOT NULL,
    role TEXT NOT NULL,
    PRIMARY KEY(collection, document, role),
    FOREIGN KEY(document, sha256) REFERENCES revision
);
CREATE TABLE build (
    id INTEGER PRIMARY KEY,
    evidence INTEGER NOT NULL REFERENCES evidence,
    label TEXT NOT NULL,
    configuration TEXT NOT NULL CHECK(json_valid(configuration)),
    locator TEXT NOT NULL,
    UNIQUE(evidence, label)
);
CREATE TABLE fact (
    id INTEGER PRIMARY KEY,
    evidence INTEGER NOT NULL REFERENCES evidence,
    collection INTEGER,
    kind TEXT NOT NULL,
    name TEXT COLLATE NOCASE,
    locator TEXT NOT NULL,
    proof TEXT NOT NULL CHECK(proof IN ('confirmado','parcial','desconhecido','fora_de_cobertura','inativo')),
    native_order INTEGER,
    payload TEXT NOT NULL CHECK(json_valid(payload)),
    UNIQUE(evidence, locator, kind),
    FOREIGN KEY(collection, evidence) REFERENCES collection(id, evidence)
);
CREATE TABLE site (
    id INTEGER PRIMARY KEY,
    document INTEGER NOT NULL,
    sha256 TEXT NOT NULL,
    start INTEGER NOT NULL CHECK(start >= 0),
    end INTEGER NOT NULL CHECK(end > start),
    line INTEGER CHECK(line > 0),
    column INTEGER CHECK(column > 0),
    UNIQUE(document, sha256, start, end),
    FOREIGN KEY(document, sha256) REFERENCES revision
);
CREATE TABLE contribution (
    fact INTEGER NOT NULL REFERENCES fact,
    ordinal INTEGER NOT NULL CHECK(ordinal >= 0),
    site INTEGER REFERENCES site,
    detail TEXT NOT NULL CHECK(json_valid(detail)),
    PRIMARY KEY(fact, ordinal)
);
CREATE TABLE edge (
    source INTEGER NOT NULL REFERENCES fact,
    kind TEXT NOT NULL,
    ordinal INTEGER NOT NULL,
    target INTEGER NOT NULL REFERENCES fact,
    PRIMARY KEY(source, kind, ordinal)
);
CREATE TRIGGER edge_scope BEFORE INSERT ON edge
WHEN (SELECT evidence FROM fact WHERE id = NEW.source) !=
     (SELECT evidence FROM fact WHERE id = NEW.target)
 OR EXISTS (SELECT 1 FROM fact a JOIN fact b
            ON a.id = NEW.source AND b.id = NEW.target
            WHERE a.collection != b.collection)
BEGIN
    SELECT RAISE(ABORT, 'aresta entre coletas independentes');
END;
CREATE TABLE build_dependency (
    build INTEGER NOT NULL REFERENCES build,
    path TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    PRIMARY KEY(build, path)
);
CREATE TABLE selection (
    build INTEGER NOT NULL REFERENCES build,
    entry INTEGER NOT NULL REFERENCES fact,
    provider INTEGER REFERENCES fact,
    reason TEXT,
    locator TEXT NOT NULL,
    PRIMARY KEY(build, entry),
    CHECK((provider IS NULL) = (reason IS NOT NULL))
);
CREATE TABLE scenario (
    singleton INTEGER PRIMARY KEY CHECK(singleton = 1),
    active_build INTEGER REFERENCES build,
    overlay TEXT NOT NULL CHECK(json_valid(overlay))
);

CREATE INDEX collection_unit_profile ON collection(unit, profile);
CREATE INDEX fact_lookup ON fact(collection, kind, name);
CREATE INDEX fact_name ON fact(kind, name);
CREATE INDEX site_position ON site(document, line, column);
CREATE INDEX contribution_site ON contribution(site, fact);
CREATE INDEX edge_reverse ON edge(target, kind, source);
CREATE INDEX dependency_reverse ON dependency(document, collection);
