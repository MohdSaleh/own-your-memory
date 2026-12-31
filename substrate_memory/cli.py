from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from .core import Store
from .postgres import enable_pgvector, migrate_sqlite_to_postgres, open_postgres_store
from .mcp_server import McpServer

def demo(store: Store) -> dict:
    prepared = store.prepare_ingest(
        title="MVP demo source",
        content="The owner prefers short final answers.\n\nExample Project is the owner's top project priority.",
        domain="personal", origin="mvp-demo", approval_state="approved", actor="demo")
    units = [u["unit_id"] for u in prepared["units"]]
    store.submit_extraction(batch_id=prepared["batch_id"], actor="demo", items=[
        {"temp_ref": "owner", "category": "People", "title": "Owner",
         "body_markdown": "## Person\n\nThe owner of this memory store.",
         "status": "Confirmed", "confidence": "High", "source_units": units,
         "evidence": "Demo source identifies the owner."},
        {"temp_ref": "preference", "category": "Claims",
         "title": "Owner prefers short final answers",
         "body_markdown": "## Claim\n\nThe owner prefers deep background work and a short final answer.",
         "status": "Confirmed", "confidence": "High", "source_units": [units[0]],
         "evidence": units[0], "relationships": [{"target": "owner", "type": "about"}]},
        {"temp_ref": "project", "category": "Projects", "title": "Example Project",
         "body_markdown": "## Project\n\nExample Project is the owner's top project priority.",
         "status": "Confirmed", "confidence": "High", "source_units": [units[1]],
         "evidence": units[1], "relationships": [{"target": "owner", "type": "owned_by"}]},
    ])
    store.verify_ingest(batch_id=prepared["batch_id"], approved=True, notes="Demo verification", actor="demo-verifier")
    return store.commit_ingest(batch_id=prepared["batch_id"], actor="demo")

def main() -> None:
    parser = argparse.ArgumentParser(description="Substrate Memory MCP Bridge MVP")
    parser.add_argument("--db", default="substrate-memory.db")
    parser.add_argument("--database-url", default=None,
                        help="PostgreSQL/Neon URL. Prefer DATABASE_URL or NEON_DATABASE_URL env vars.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init")
    sub.add_parser("demo")
    sub.add_parser("status")
    sub.add_parser("serve")
    sub.add_parser("enable-pgvector")
    migrate = sub.add_parser("migrate-sqlite-to-postgres")
    migrate.add_argument("--source-db", required=True)
    export = sub.add_parser("export")
    export.add_argument("output_dir")
    search = sub.add_parser("search")
    search.add_argument("query")
    args = parser.parse_args()
    use_postgres = bool(args.database_url or os.environ.get("DATABASE_URL") or os.environ.get("NEON_DATABASE_URL"))
    store = open_postgres_store(args.database_url) if use_postgres else Store(Path(args.db))
    if args.command == "init":
        print(json.dumps({"backend": store.backend, "database": store.location, "categories": store.list_categories()}, indent=2))
    elif args.command == "demo":
        print(json.dumps(demo(store), indent=2))
    elif args.command == "status":
        print(json.dumps(store.status(), indent=2))
    elif args.command == "export":
        print(json.dumps(store.export_markdown(args.output_dir), indent=2))
    elif args.command == "search":
        print(json.dumps(store.search(args.query), indent=2))
    elif args.command == "enable-pgvector":
        print(json.dumps(enable_pgvector(store), indent=2))
    elif args.command == "migrate-sqlite-to-postgres":
        source = Store(Path(args.source_db))
        print(json.dumps(migrate_sqlite_to_postgres(source, store), indent=2))
    elif args.command == "serve":
        McpServer(store).serve_stdio()

if __name__ == "__main__":
    main()
