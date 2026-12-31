from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

CATEGORIES: dict[str, dict[str, str]] = {
    "Arguments": {"prefix": "AR", "purpose": "Structured logical arguments about claims"},
    "Claims": {"prefix": "CL", "purpose": "Assertions supported or challenged by evidence"},
    "Experiments": {"prefix": "EX", "purpose": "Scientific or social experiments"},
    "Frames": {"prefix": "FR", "purpose": "Mental models or worldviews"},
    "Funding-Sources": {"prefix": "FS", "purpose": "Potential or actual funding sources"},
    "Ideas": {"prefix": "ID", "purpose": "Concepts that could become solutions or projects"},
    "Models": {"prefix": "MO", "purpose": "Ways of understanding the world"},
    "Organizations": {"prefix": "OR", "purpose": "Groups and organisations"},
    "Outcomes": {"prefix": "OU", "purpose": "Results from projects or experiments"},
    "People": {"prefix": "PE", "purpose": "Individuals"},
    "Plans": {"prefix": "PL", "purpose": "Comprehensive plans"},
    "Problems": {"prefix": "PR", "purpose": "Issues and challenges"},
    "Projects": {"prefix": "PJ", "purpose": "Active initiatives"},
    "Questions": {"prefix": "QU", "purpose": "Open questions"},
    "Results": {"prefix": "RE", "purpose": "Specific outputs"},
    "Risks": {"prefix": "RI", "purpose": "Potential negative consequences"},
    "Solutions": {"prefix": "SO", "purpose": "Proposed approaches to problems"},
    "Threats": {"prefix": "TH", "purpose": "External challenges"},
    "Values": {"prefix": "VA", "purpose": "Core principles"},
}
PREFIX_TO_CATEGORY = {v["prefix"]: k for k, v in CATEGORIES.items()}
STATUSES = {"Proposed", "Confirmed", "Supported", "Hypothesis", "Disputed", "Stale", "Archived", "Rejected"}
CONFIDENCE = {"Low", "Medium", "High"}
SECRET_PATTERNS = [
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\bghp_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"\b(?:password|api[_ -]?key|secret|otp)\s*[:=]\s*\S+", re.I),
    re.compile(r"\b(?:\d[ -]*?){13,19}\b"),
]

def now() -> str:
    return datetime.now(timezone.utc).isoformat()

def slug(title: str) -> str:
    value = re.sub(r"[^A-Za-z0-9]+", "_", title.strip()).strip("_")
    return (value[:90] or "Untitled")

def contains_secret(text: str) -> bool:
    return any(pattern.search(text or "") for pattern in SECRET_PATTERNS)

class MemoryError(ValueError):
    pass

class Row(dict):
    """Dict row that also supports positional access, like sqlite3.Row."""
    def __getitem__(self, key):
        if isinstance(key, int):
            return list(self.values())[key]
        return super().__getitem__(key)

class Cursor:
    def __init__(self, cursor):
        self._cursor = cursor
    def _row(self, row):
        if row is None:
            return None
        if isinstance(row, dict):
            return Row({k: (json.dumps(v) if isinstance(v, (dict, list)) else
                            v.isoformat() if hasattr(v, "isoformat") and not isinstance(v, str) else v)
                        for k, v in row.items()})
        return Row(row)
    def fetchone(self):
        return self._row(self._cursor.fetchone())
    def fetchall(self):
        return [self._row(r) for r in self._cursor.fetchall()]
    def __iter__(self):
        return iter(self.fetchall())

class SQLiteConnection:
    backend = "sqlite"
    def __init__(self, path: Path):
        self._conn = sqlite3.connect(path)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys=ON")
        self._conn.execute("PRAGMA journal_mode=WAL")
    def execute(self, sql: str, params: Iterable[Any] = ()):
        return Cursor(self._conn.execute(sql, tuple(params)))
    def executescript(self, sql: str):
        self._conn.executescript(sql)
    def commit(self):
        self._conn.commit()
    def close(self):
        self._conn.close()
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc, tb):
        if exc_type:
            self._conn.rollback()
        else:
            self._conn.commit()
        return False

@dataclass
class Store:
    db_path: Path | None = None
    connection: Any | None = None
    backend: str = "sqlite"
    location: str | None = None
    schema_sql: str | None = None

    def __post_init__(self) -> None:
        if self.connection is not None:
            self.conn = self.connection
            self.backend = getattr(self.conn, "backend", self.backend)
            self.location = self.location or self.backend
        else:
            if self.db_path is None:
                raise MemoryError("db_path or connection is required")
            self.db_path = Path(self.db_path)
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            self.conn = SQLiteConnection(self.db_path)
            self.location = str(self.db_path)
        self._init_schema()

    def close(self) -> None:
        self.conn.close()

    def _init_schema(self) -> None:
        self.conn.executescript(self.schema_sql or """
        CREATE TABLE IF NOT EXISTS categories(
          name TEXT PRIMARY KEY, prefix TEXT UNIQUE NOT NULL, purpose TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS id_counters(prefix TEXT PRIMARY KEY, next_value INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS sources(
          id TEXT PRIMARY KEY, title TEXT NOT NULL, origin TEXT, domain TEXT NOT NULL,
          approval_state TEXT NOT NULL, content TEXT NOT NULL, content_hash TEXT NOT NULL,
          created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS source_units(
          source_id TEXT NOT NULL REFERENCES sources(id), unit_id TEXT NOT NULL,
          ordinal INTEGER NOT NULL, text TEXT NOT NULL, PRIMARY KEY(source_id, unit_id));
        CREATE TABLE IF NOT EXISTS entities(
          id TEXT PRIMARY KEY, category TEXT NOT NULL REFERENCES categories(name),
          title TEXT NOT NULL, body_markdown TEXT NOT NULL, status TEXT NOT NULL,
          confidence TEXT NOT NULL, domain TEXT NOT NULL, metadata_json TEXT NOT NULL,
          version INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS entity_versions(
          entity_id TEXT NOT NULL, version INTEGER NOT NULL, title TEXT NOT NULL,
          body_markdown TEXT NOT NULL, status TEXT NOT NULL, confidence TEXT NOT NULL,
          metadata_json TEXT NOT NULL, changed_at TEXT NOT NULL, change_reason TEXT,
          PRIMARY KEY(entity_id, version));
        CREATE TABLE IF NOT EXISTS relationships(
          source_entity_id TEXT NOT NULL, target_entity_id TEXT NOT NULL,
          relation_type TEXT NOT NULL, created_at TEXT NOT NULL,
          PRIMARY KEY(source_entity_id, target_entity_id, relation_type));
        CREATE TABLE IF NOT EXISTS provenance(
          entity_id TEXT NOT NULL, source_id TEXT NOT NULL, source_units_json TEXT NOT NULL,
          evidence TEXT, batch_id TEXT, created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS batches(
          id TEXT PRIMARY KEY, source_id TEXT NOT NULL REFERENCES sources(id),
          state TEXT NOT NULL, extraction_json TEXT, verification_json TEXT,
          created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS coverage(
          batch_id TEXT NOT NULL, unit_id TEXT NOT NULL, disposition TEXT NOT NULL,
          reason TEXT, PRIMARY KEY(batch_id, unit_id));
        CREATE TABLE IF NOT EXISTS app_config(
          key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS oauth_clients(
          client_id TEXT PRIMARY KEY, client_name TEXT NOT NULL,
          redirect_uris TEXT NOT NULL, created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS oauth_refresh_tokens(
          token_hash TEXT PRIMARY KEY, client_id TEXT NOT NULL, scope TEXT NOT NULL,
          expires_at REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS oauth_codes(
          code_hash TEXT PRIMARY KEY, client_id TEXT NOT NULL,
          redirect_uri TEXT NOT NULL, scope TEXT NOT NULL,
          challenge TEXT NOT NULL, expires_at REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS audit_log(
          id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT NOT NULL, actor TEXT,
          details_json TEXT NOT NULL, created_at TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS idx_entities_domain_status ON entities(domain,status);
        CREATE INDEX IF NOT EXISTS idx_entities_category ON entities(category);
        CREATE INDEX IF NOT EXISTS idx_rel_source ON relationships(source_entity_id);
        CREATE INDEX IF NOT EXISTS idx_rel_target ON relationships(target_entity_id);
        """)
        for name, spec in CATEGORIES.items():
            self.conn.execute("INSERT OR IGNORE INTO categories VALUES(?,?,?)", (name, spec["prefix"], spec["purpose"]))
            self.conn.execute("INSERT OR IGNORE INTO id_counters VALUES(?,1)", (spec["prefix"],))
        self.conn.execute("INSERT OR IGNORE INTO id_counters VALUES('SRC',1)")
        self.conn.commit()

    def _audit(self, action: str, actor: str | None, details: dict[str, Any]) -> None:
        self.conn.execute("INSERT INTO audit_log(action,actor,details_json,created_at) VALUES(?,?,?,?)",
                          (action, actor, json.dumps(details, sort_keys=True), now()))

    def _next_id(self, prefix: str) -> str:
        row = self.conn.execute(
            "UPDATE id_counters SET next_value=next_value+1 WHERE prefix=? RETURNING next_value",
            (prefix,)).fetchone()
        if row is None:
            raise MemoryError(f"Unknown ID prefix: {prefix}")
        return f"{prefix}-{int(row[0]) - 1:05d}"

    def list_categories(self) -> list[dict[str, str]]:
        return [dict(r) for r in self.conn.execute("SELECT name,prefix,purpose FROM categories ORDER BY name")]

    def status(self) -> dict[str, Any]:
        counts = {r[0]: int(r[1]) for r in self.conn.execute("SELECT category,COUNT(*) FROM entities GROUP BY category")}
        return {"backend": self.backend, "database": self.location, "entities": sum(counts.values()), "by_category": counts,
                "sources": int(self.conn.execute("SELECT COUNT(*) FROM sources").fetchone()[0]),
                "relationships": int(self.conn.execute("SELECT COUNT(*) FROM relationships").fetchone()[0]),
                "batches": {r[0]: int(r[1]) for r in self.conn.execute("SELECT state,COUNT(*) FROM batches GROUP BY state")}}

    def get_config(self, key: str) -> str | None:
        try:
            row = self.conn.execute("SELECT value FROM app_config WHERE key=?", (key,)).fetchone()
        except Exception:
            return None
        return row[0] if row else None

    def set_config(self, key: str, value: str) -> None:
        self.conn.execute("INSERT OR IGNORE INTO app_config(key,value) VALUES(?,?)", (key, value))
        self.conn.commit()

    def prepare_ingest(self, *, title: str, content: str, domain: str = "personal",
                       origin: str | None = None, approval_state: str = "proposed",
                       actor: str | None = None) -> dict[str, Any]:
        if not content.strip():
            raise MemoryError("Source content is empty")
        if contains_secret(content):
            raise MemoryError("Source appears to contain a secret; remove it before ingestion")
        units = [u.strip() for u in re.split(r"\n\s*\n", content.strip()) if u.strip()]
        if len(units) == 1:
            units = [u.strip() for u in content.splitlines() if u.strip()]
        with self.conn:
            source_id = self._next_id("SRC")
            batch_id = "BATCH-" + uuid.uuid4().hex[:12]
            digest = hashlib.sha256(content.encode()).hexdigest()
            self.conn.execute("INSERT INTO sources VALUES(?,?,?,?,?,?,?,?)",
                              (source_id, title, origin, domain, approval_state, content, digest, now()))
            unit_rows = []
            for i, text in enumerate(units, 1):
                unit_id = f"U{i:04d}"
                self.conn.execute("INSERT INTO source_units VALUES(?,?,?,?)", (source_id, unit_id, i, text))
                unit_rows.append({"unit_id": unit_id, "text": text})
            self.conn.execute("INSERT INTO batches VALUES(?,?,?,?,?,?,?)",
                              (batch_id, source_id, "prepared", None, None, now(), now()))
            self._audit("prepare_ingest", actor, {"batch_id": batch_id, "source_id": source_id, "units": len(units)})
        return {"batch_id": batch_id, "source_id": source_id, "domain": domain,
                "approval_state": approval_state, "units": unit_rows,
                "categories": self.list_categories(),
                "extraction_contract": {
                    "items": "category,title,body_markdown,status,confidence,source_units,evidence,relationships,temp_ref,target_id",
                    "exclusions": "Every unit not used by an item needs unit_id and reason.",
                    "relationships": "Use existing entity IDs or temp_ref values from this batch."}}

    def _batch(self, batch_id: str) -> Row:
        row = self.conn.execute("SELECT * FROM batches WHERE id=?", (batch_id,)).fetchone()
        if row is None:
            raise MemoryError(f"Unknown batch: {batch_id}")
        return row

    def submit_extraction(self, *, batch_id: str, items: list[dict[str, Any]],
                          exclusions: list[dict[str, Any]] | None = None,
                          actor: str | None = None) -> dict[str, Any]:
        batch = self._batch(batch_id)
        if batch["state"] not in {"prepared", "submitted", "rejected"}:
            raise MemoryError(f"Batch cannot accept extraction in state {batch['state']}")
        source = self.conn.execute("SELECT * FROM sources WHERE id=?", (batch["source_id"],)).fetchone()
        valid_units = {r[0] for r in self.conn.execute("SELECT unit_id FROM source_units WHERE source_id=?", (source["id"],))}
        covered: set[str] = set()
        temp_refs: set[str] = set()
        errors: list[str] = []
        for idx, item in enumerate(items):
            label = item.get("temp_ref") or f"item[{idx}]"
            if item.get("temp_ref"):
                if item["temp_ref"] in temp_refs:
                    errors.append(f"{label}: duplicate temp_ref")
                temp_refs.add(item["temp_ref"])
            if item.get("category") not in CATEGORIES:
                errors.append(f"{label}: invalid category {item.get('category')!r}")
            if not str(item.get("title", "")).strip():
                errors.append(f"{label}: title is required")
            if not str(item.get("body_markdown", "")).strip():
                errors.append(f"{label}: body_markdown is required")
            if item.get("status", "Proposed") not in STATUSES:
                errors.append(f"{label}: invalid status")
            if item.get("confidence", "Medium") not in CONFIDENCE:
                errors.append(f"{label}: invalid confidence")
            if item.get("status") == "Confirmed" and source["approval_state"] != "approved":
                errors.append(f"{label}: Confirmed requires an approved source")
            units = item.get("source_units") or []
            if not units:
                errors.append(f"{label}: source_units are required")
            for unit in units:
                if unit not in valid_units:
                    errors.append(f"{label}: unknown source unit {unit}")
                covered.add(unit)
            if contains_secret(str(item.get("title", "")) + "\n" + str(item.get("body_markdown", ""))):
                errors.append(f"{label}: appears to contain a secret")
            target = item.get("target_id")
            if target and not self._entity_exists(target):
                errors.append(f"{label}: target_id does not exist: {target}")
        exclusion_map: dict[str, str] = {}
        for exclusion in exclusions or []:
            unit, reason = exclusion.get("unit_id"), str(exclusion.get("reason", "")).strip()
            if unit not in valid_units:
                errors.append(f"exclusion: unknown unit {unit}")
            if not reason:
                errors.append(f"exclusion {unit}: reason is required")
            exclusion_map[unit] = reason
            covered.add(unit)
        missing = sorted(valid_units - covered)
        if missing:
            errors.append("Uncovered source units: " + ", ".join(missing))
        # Relationship targets are checked after all temp refs are known.
        for idx, item in enumerate(items):
            for rel in item.get("relationships") or []:
                target = rel.get("target")
                if target not in temp_refs and not self._entity_exists(str(target)):
                    errors.append(f"item[{idx}]: relationship target does not exist: {target}")
        if errors:
            raise MemoryError("; ".join(errors))
        payload = {"items": items, "exclusions": exclusions or []}
        with self.conn:
            self.conn.execute("UPDATE batches SET state='submitted',extraction_json=?,updated_at=? WHERE id=?",
                              (json.dumps(payload), now(), batch_id))
            self.conn.execute("DELETE FROM coverage WHERE batch_id=?", (batch_id,))
            for unit in sorted(valid_units):
                disposition = "excluded" if unit in exclusion_map and unit not in {
                    u for item in items for u in item.get("source_units", [])} else "extracted"
                self.conn.execute("INSERT INTO coverage VALUES(?,?,?,?)",
                                  (batch_id, unit, disposition, exclusion_map.get(unit)))
            self._audit("submit_extraction", actor, {"batch_id": batch_id, "items": len(items)})
        return {"batch_id": batch_id, "state": "submitted", "items": len(items),
                "covered_units": len(covered), "total_units": len(valid_units)}

    def verify_ingest(self, *, batch_id: str, approved: bool, notes: str = "",
                      actor: str | None = None) -> dict[str, Any]:
        batch = self._batch(batch_id)
        if batch["state"] != "submitted":
            raise MemoryError("Only a submitted batch can be verified")
        state = "verified" if approved else "rejected"
        receipt = {"approved": approved, "notes": notes, "verified_at": now(),
                   "token": uuid.uuid4().hex}
        with self.conn:
            self.conn.execute("UPDATE batches SET state=?,verification_json=?,updated_at=? WHERE id=?",
                              (state, json.dumps(receipt), now(), batch_id))
            self._audit("verify_ingest", actor, {"batch_id": batch_id, "approved": approved})
        return {"batch_id": batch_id, "state": state, "verification": receipt}

    def _entity_exists(self, entity_id: str) -> bool:
        return self.conn.execute("SELECT 1 FROM entities WHERE id=?", (entity_id,)).fetchone() is not None

    def commit_ingest(self, *, batch_id: str, actor: str | None = None) -> dict[str, Any]:
        batch = self._batch(batch_id)
        if batch["state"] != "verified":
            raise MemoryError("Only a verified batch can be committed")
        source = self.conn.execute("SELECT * FROM sources WHERE id=?", (batch["source_id"],)).fetchone()
        payload = json.loads(batch["extraction_json"])
        items = payload["items"]
        created: list[str] = []
        updated: list[str] = []
        temp_to_id: dict[str, str] = {}
        with self.conn:
            # Allocate all IDs first so same-batch relationships resolve.
            for item in items:
                if item.get("target_id"):
                    entity_id = item["target_id"]
                else:
                    entity_id = self._next_id(CATEGORIES[item["category"]]["prefix"])
                if item.get("temp_ref"):
                    temp_to_id[item["temp_ref"]] = entity_id
                item["_resolved_id"] = entity_id
            for item in items:
                entity_id = item["_resolved_id"]
                metadata = item.get("metadata") or {}
                if item.get("target_id"):
                    old = self.conn.execute("SELECT * FROM entities WHERE id=?", (entity_id,)).fetchone()
                    if old["category"] != item["category"]:
                        raise MemoryError(f"Category cannot change for {entity_id}")
                    version = int(old["version"]) + 1
                    self.conn.execute("""UPDATE entities SET title=?,body_markdown=?,status=?,confidence=?,
                        metadata_json=?,version=?,updated_at=? WHERE id=?""",
                        (item["title"], item["body_markdown"], item.get("status", "Proposed"),
                         item.get("confidence", "Medium"), json.dumps(metadata), version, now(), entity_id))
                    updated.append(entity_id)
                else:
                    version = 1
                    self.conn.execute("INSERT INTO entities VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                        (entity_id, item["category"], item["title"], item["body_markdown"],
                         item.get("status", "Proposed"), item.get("confidence", "Medium"),
                         source["domain"], json.dumps(metadata), version, now(), now()))
                    created.append(entity_id)
                self.conn.execute("INSERT INTO entity_versions VALUES(?,?,?,?,?,?,?,?,?)",
                    (entity_id, version, item["title"], item["body_markdown"],
                     item.get("status", "Proposed"), item.get("confidence", "Medium"),
                     json.dumps(metadata), now(), item.get("change_reason")))
                self.conn.execute("INSERT INTO provenance VALUES(?,?,?,?,?,?)",
                    (entity_id, source["id"], json.dumps(item.get("source_units", [])),
                     item.get("evidence"), batch_id, now()))
            for item in items:
                for rel in item.get("relationships") or []:
                    target = temp_to_id.get(rel["target"], rel["target"])
                    self.conn.execute("INSERT OR IGNORE INTO relationships VALUES(?,?,?,?)",
                                      (item["_resolved_id"], target, rel.get("type", "related_to"), now()))
            self.conn.execute("UPDATE batches SET state='committed',updated_at=? WHERE id=?", (now(), batch_id))
            self._audit("commit_ingest", actor, {"batch_id": batch_id, "created": created, "updated": updated})
        return {"batch_id": batch_id, "state": "committed", "created": created, "updated": updated,
                "temp_ref_map": temp_to_id}

    def _entity_dict(self, row: Row, *, include_body: bool = True) -> dict[str, Any]:
        data = dict(row)
        data["metadata"] = json.loads(data.pop("metadata_json") or "{}")
        if not include_body:
            data.pop("body_markdown", None)
        data["relationships"] = [dict(r) for r in self.conn.execute(
            "SELECT target_entity_id AS target,relation_type AS type FROM relationships WHERE source_entity_id=? ORDER BY target_entity_id",
            (row["id"],))]
        data["incoming_relationships"] = [dict(r) for r in self.conn.execute(
            "SELECT source_entity_id AS source,relation_type AS type FROM relationships WHERE target_entity_id=? ORDER BY source_entity_id",
            (row["id"],))]
        data["provenance"] = [dict(r) for r in self.conn.execute(
            "SELECT source_id,source_units_json,evidence,batch_id,created_at FROM provenance WHERE entity_id=? ORDER BY created_at",
            (row["id"],))]
        for p in data["provenance"]:
            p["source_units"] = json.loads(p.pop("source_units_json"))
        return data

    def get_entity(self, entity_id: str, *, domains: Iterable[str] | None = None) -> dict[str, Any]:
        row = self.conn.execute("SELECT * FROM entities WHERE id=?", (entity_id,)).fetchone()
        if row is None or (domains is not None and row["domain"] not in set(domains)):
            raise MemoryError(f"Entity not found or not authorised: {entity_id}")
        return self._entity_dict(row)

    def search(self, query: str, *, domains: Iterable[str] | None = None,
               categories: Iterable[str] | None = None, statuses: Iterable[str] | None = None,
               limit: int = 20, include_archived: bool = False) -> list[dict[str, Any]]:
        terms = [t.lower() for t in re.findall(r"[A-Za-z0-9]+", query) if len(t) > 1]
        rows = self.conn.execute("SELECT * FROM entities ORDER BY updated_at DESC").fetchall()
        allowed_domains = set(domains) if domains is not None else None
        allowed_categories = set(categories) if categories else None
        allowed_statuses = set(statuses) if statuses else None
        results: list[tuple[int, dict[str, Any]]] = []
        for row in rows:
            if allowed_domains is not None and row["domain"] not in allowed_domains:
                continue
            if allowed_categories and row["category"] not in allowed_categories:
                continue
            if allowed_statuses and row["status"] not in allowed_statuses:
                continue
            if not include_archived and row["status"] in {"Archived", "Rejected", "Stale"}:
                continue
            haystack = f"{row['id']} {row['category']} {row['title']} {row['body_markdown']}".lower()
            score = sum(haystack.count(term) for term in terms)
            if row["id"].lower() == query.strip().lower():
                score += 100
            if terms and score == 0:
                continue
            item = self._entity_dict(row, include_body=False)
            body = row["body_markdown"]
            item["snippet"] = body[:320].replace("\n", " ")
            item["score"] = score
            item["why_matched"] = "exact ID" if score >= 100 else "text/category/title match"
            results.append((score, item))
        results.sort(key=lambda x: (-x[0], x[1]["id"]))
        return [item for _, item in results[:max(1, min(limit, 100))]]

    def traverse(self, entity_ids: list[str], *, depth: int = 1,
                 domains: Iterable[str] | None = None) -> dict[str, Any]:
        allowed = set(domains) if domains is not None else None
        seen: dict[str, dict[str, Any]] = {}
        frontier = list(entity_ids)
        edges: list[dict[str, str]] = []
        for _ in range(max(0, min(depth, 5)) + 1):
            next_frontier: list[str] = []
            for entity_id in frontier:
                if entity_id in seen:
                    continue
                try:
                    entity = self.get_entity(entity_id, domains=allowed)
                except MemoryError:
                    continue
                seen[entity_id] = entity
                for rel in entity["relationships"]:
                    edges.append({"source": entity_id, "target": rel["target"], "type": rel["type"]})
                    next_frontier.append(rel["target"])
                for rel in entity["incoming_relationships"]:
                    edges.append({"source": rel["source"], "target": entity_id, "type": rel["type"]})
                    next_frontier.append(rel["source"])
            frontier = next_frontier
            if not frontier:
                break
        unique_edges = [dict(t) for t in {tuple(sorted(e.items())) for e in edges}]
        return {"entities": list(seen.values()), "edges": unique_edges}

    def context_pack(self, objective: str, *, domains: Iterable[str] | None = None,
                     limit: int = 12, depth: int = 1) -> dict[str, Any]:
        hits = self.search(objective, domains=domains, limit=limit)
        graph = self.traverse([h["id"] for h in hits], depth=depth, domains=domains)
        entities = graph["entities"][:max(limit, 1) * 2]
        return {"objective": objective, "entities": entities, "edges": graph["edges"],
                "citation_rule": "Cite entity IDs; distinguish Confirmed from Proposed/Hypothesis."}

    def compare_entities(self, entity_ids: list[str], *, domains: Iterable[str] | None = None,
                         include_bodies: bool = True) -> dict[str, Any]:
        """Side-by-side comparison of 2-4 entities with provenance and
        deterministic difference signals. Read-only; never picks a winner
        automatically -- precedence_hint is a hint from stored fields only."""
        unique = list(dict.fromkeys(str(i).strip() for i in (entity_ids or []) if str(i).strip()))
        if len(unique) < 2:
            raise MemoryError("memory_compare needs at least 2 distinct entity IDs")
        if len(unique) > 4:
            raise MemoryError("memory_compare accepts at most 4 entity IDs")
        entities = [self.get_entity(eid, domains=domains) for eid in unique]

        status_rank = {"Confirmed": 4, "Proposed": 3, "Hypothesis": 2,
                       "Stale": 1, "Archived": 0, "Rejected": 0}
        confidence_rank = {"high": 3, "medium": 2, "low": 1}

        def lines(body: str) -> list[str]:
            out = []
            for raw in (body or "").splitlines():
                s = raw.strip().lstrip("#-* ").strip()
                if len(s) >= 12:
                    out.append(s)
            return out

        line_sets = {e["id"]: set(lines(e.get("body_markdown", ""))) for e in entities}
        only_in = {}
        for e in entities:
            others = set().union(*(s for k, s in line_sets.items() if k != e["id"])) if len(entities) > 1 else set()
            only_in[e["id"]] = sorted(line_sets[e["id"]] - others)[:10]

        targets = [{r["target"] for r in e.get("relationships", [])} for e in entities]
        shared_targets = sorted(set.intersection(*targets)) if targets else []

        newest = max(entities, key=lambda e: e.get("updated_at", ""))
        highest_version = max(entities, key=lambda e: int(e.get("version", 1)))
        best_status = max(entities, key=lambda e: status_rank.get(e.get("status", ""), 0))
        best_conf = max(entities, key=lambda e: confidence_rank.get(str(e.get("confidence", "")).lower(), 0))

        signals = []
        statuses = {e["id"]: e.get("status") for e in entities}
        if len(set(statuses.values())) > 1:
            signals.append(f"{best_status['id']} has the strongest status ({best_status.get('status')}); "
                           + ", ".join(f"{i} is {s}" for i, s in statuses.items() if i != best_status["id"]) + ".")
        if len({e.get("updated_at") for e in entities}) > 1:
            signals.append(f"{newest['id']} was updated most recently ({str(newest.get('updated_at'))[:10]}).")
        if len({int(e.get("version", 1)) for e in entities}) > 1:
            signals.append(f"{highest_version['id']} has the highest version (v{highest_version.get('version')}).")
        if len({str(e.get("confidence", "")).lower() for e in entities}) > 1:
            signals.append(f"{best_conf['id']} has the highest confidence ({best_conf.get('confidence')}).")
        for e in entities:
            if e.get("status") in {"Archived", "Rejected", "Stale"}:
                signals.append(f"{e['id']} is {e.get('status')} -- treat its content as superseded unless the owner says otherwise.")

        scores = {e["id"]: 0 for e in entities}
        for winner in (best_status, newest, highest_version, best_conf):
            scores[winner["id"]] += 1
        top = max(scores.values()); leaders = [i for i, s in scores.items() if s == top]
        if len(leaders) == 1 and top >= 2:
            hint = (f"{leaders[0]} has stronger stored signals (status/recency/version/confidence). "
                    "Hint only: surface the conflict to the owner when it changes the answer.")
        else:
            hint = "Signals are mixed; no clear precedence from stored fields. Surface the conflict to the owner if it changes the answer."

        out_entities = []
        for e in entities:
            item = dict(e)
            if not include_bodies:
                item.pop("body_markdown", None)
            out_entities.append(item)

        return {
            "entities": out_entities,
            "comparison": {
                "same_category": len({e.get("category") for e in entities}) == 1,
                "same_domain": len({e.get("domain") for e in entities}) == 1,
                "statuses": statuses,
                "newest_updated_id": newest["id"],
                "highest_version_id": highest_version["id"],
                "shared_relationship_targets": shared_targets,
                "only_in": only_in,
                "signals": signals,
                "precedence_hint": hint,
                "citation_rule": "Cite both/all entity IDs; distinguish Confirmed from Proposed/Hypothesis; never silently pick one side of a conflict.",
            },
        }

    def approve_entity(self, entity_id: str, *, actor: str | None = None) -> dict[str, Any]:
        return self._set_status(entity_id, "Confirmed", actor=actor)

    def archive_entity(self, entity_id: str, *, reason: str = "", actor: str | None = None) -> dict[str, Any]:
        return self._set_status(entity_id, "Archived", actor=actor, reason=reason)

    def _set_status(self, entity_id: str, status: str, *, actor: str | None = None,
                    reason: str = "") -> dict[str, Any]:
        row = self.conn.execute("SELECT * FROM entities WHERE id=?", (entity_id,)).fetchone()
        if row is None:
            raise MemoryError(f"Unknown entity: {entity_id}")
        version = int(row["version"]) + 1
        with self.conn:
            self.conn.execute("UPDATE entities SET status=?,version=?,updated_at=? WHERE id=?",
                              (status, version, now(), entity_id))
            self.conn.execute("INSERT INTO entity_versions VALUES(?,?,?,?,?,?,?,?,?)",
                (entity_id, version, row["title"], row["body_markdown"], status,
                 row["confidence"], row["metadata_json"], now(), reason or status))
            self._audit("set_status", actor, {"entity_id": entity_id, "status": status, "reason": reason})
        return self.get_entity(entity_id)

    def render_markdown(self, entity: dict[str, Any]) -> str:
        lines = [f"# {entity['id']} — {entity['title']}", "",
                 f"**Category:** {entity['category'][:-1] if entity['category'].endswith('s') else entity['category']}",
                 f"**Created:** {entity['created_at'][:10]}",
                 f"**Updated:** {entity['updated_at'][:10]}",
                 f"**Status:** {entity['status']}",
                 f"**Confidence:** {entity['confidence']}",
                 f"**Domain:** {entity['domain']}"]
        for p in entity.get("provenance", []):
            lines.append(f"**Source:** {p['source_id']} units {', '.join(p['source_units'])}")
        lines += ["", "---", "", entity["body_markdown"].strip(), "", "## Related", ""]
        if entity.get("relationships"):
            for rel in entity["relationships"]:
                try:
                    target = self.get_entity(rel["target"])
                    lines.append(f"- [{target['id']} — {target['title']}](../{target['category']}/{target['id']}—{slug(target['title'])}.md) ({rel['type']})")
                except MemoryError:
                    lines.append(f"- {rel['target']} ({rel['type']})")
        else:
            lines.append("- None recorded.")
        return "\n".join(lines) + "\n"

    def export_markdown(self, output_dir: str | Path, *, domains: Iterable[str] | None = None) -> dict[str, Any]:
        root = Path(output_dir)
        allowed = set(domains) if domains is not None else None
        written: list[str] = []
        for category in CATEGORIES:
            (root / category).mkdir(parents=True, exist_ok=True)
        for row in self.conn.execute("SELECT * FROM entities ORDER BY id"):
            if allowed is not None and row["domain"] not in allowed:
                continue
            entity = self._entity_dict(row)
            path = root / row["category"] / f"{row['id']}—{slug(row['title'])}.md"
            path.write_text(self.render_markdown(entity), encoding="utf-8")
            written.append(str(path))
        return {"output_dir": str(root), "files": len(written), "paths": written}
