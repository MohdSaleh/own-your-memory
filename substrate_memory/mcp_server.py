from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any, Callable

from .core import MemoryError, Store
from .postgres import open_postgres_store
from .skills import SKILLS, get_skill, list_skills

TOOLS: list[dict[str, Any]] = [
    {"name": "search", "description": "Search Substrate memory entities", "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}, "domains": {"type": "array", "items": {"type": "string"}}, "limit": {"type": "integer"}}, "required": ["query"]}},
    {"name": "fetch", "description": "Fetch one entity by stable ID", "inputSchema": {"type": "object", "properties": {"id": {"type": "string"}, "domains": {"type": "array", "items": {"type": "string"}}}, "required": ["id"]}},
    {"name": "memory_compare", "description": "Compare 2-4 Substrate memory entities side by side with provenance and difference signals. Use when recalled memories conflict or may be outdated, before answering.", "inputSchema": {"type": "object", "properties": {"entity_ids": {"type": "array", "items": {"type": "string"}, "minItems": 2, "maxItems": 4}, "domains": {"type": "array", "items": {"type": "string"}}, "include_bodies": {"type": "boolean"}}, "required": ["entity_ids"]}},
    {"name": "memory_list_categories", "description": "List upstream Substrate categories", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "memory_status", "description": "Show store status", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "memory_context_pack", "description": "Retrieve cited entity context for an objective", "inputSchema": {"type": "object", "properties": {"objective": {"type": "string"}, "domains": {"type": "array", "items": {"type": "string"}}, "limit": {"type": "integer"}, "depth": {"type": "integer"}}, "required": ["objective"]}},
    {"name": "memory_traverse", "description": "Traverse explicit entity relationships", "inputSchema": {"type": "object", "properties": {"entity_ids": {"type": "array", "items": {"type": "string"}}, "depth": {"type": "integer"}, "domains": {"type": "array", "items": {"type": "string"}}}, "required": ["entity_ids"]}},
    {"name": "memory_prepare_ingest", "description": "Capture a source and create a coverage ledger", "inputSchema": {"type": "object", "properties": {"title": {"type": "string"}, "content": {"type": "string"}, "domain": {"type": "string"}, "origin": {"type": "string"}, "approval_state": {"type": "string"}}, "required": ["title", "content"]}},
    {"name": "memory_submit_extraction", "description": "Submit structured entity extraction with full source coverage", "inputSchema": {"type": "object", "properties": {"batch_id": {"type": "string"}, "items": {"type": "array", "items": {"type": "object"}}, "exclusions": {"type": "array", "items": {"type": "object"}}}, "required": ["batch_id", "items"]}},
    {"name": "memory_verify_ingest", "description": "Record a separate verification decision", "inputSchema": {"type": "object", "properties": {"batch_id": {"type": "string"}, "approved": {"type": "boolean"}, "notes": {"type": "string"}}, "required": ["batch_id", "approved"]}},
    {"name": "memory_commit_ingest", "description": "Commit a verified extraction all-or-nothing", "inputSchema": {"type": "object", "properties": {"batch_id": {"type": "string"}}, "required": ["batch_id"]}},
    {"name": "memory_approve", "description": "Approve an entity as Confirmed", "inputSchema": {"type": "object", "properties": {"entity_id": {"type": "string"}}, "required": ["entity_id"]}},
    {"name": "memory_archive", "description": "Archive an entity without deleting its ID", "inputSchema": {"type": "object", "properties": {"entity_id": {"type": "string"}, "reason": {"type": "string"}}, "required": ["entity_id"]}},
    {"name": "memory_list_skills", "description": "List agent skills (playbooks) for using this memory", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "memory_get_skill", "description": "Get one agent skill playbook by name", "inputSchema": {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]}},
    {"name": "memory_export_markdown", "description": "Export canonical entities as Substrate Markdown files", "inputSchema": {"type": "object", "properties": {"output_dir": {"type": "string"}, "domains": {"type": "array", "items": {"type": "string"}}}, "required": ["output_dir"]}},
]

class McpServer:
    def __init__(self, store: Store, actor: str = "mcp-client"):
        self.store = store
        self.actor = actor
        self.handlers: dict[str, Callable[[dict[str, Any]], Any]] = {
            "search": lambda a: self.store.search(a["query"], domains=a.get("domains"), limit=a.get("limit", 20)),
            "fetch": lambda a: self.store.get_entity(a["id"], domains=a.get("domains")),
            "memory_compare": lambda a: self.store.compare_entities(a["entity_ids"], domains=a.get("domains"), include_bodies=a.get("include_bodies", True)),
            "memory_list_categories": lambda a: self.store.list_categories(),
            "memory_status": lambda a: self.store.status(),
            "memory_context_pack": lambda a: self.store.context_pack(a["objective"], domains=a.get("domains"), limit=a.get("limit", 12), depth=a.get("depth", 1)),
            "memory_traverse": lambda a: self.store.traverse(a["entity_ids"], depth=a.get("depth", 1), domains=a.get("domains")),
            "memory_prepare_ingest": lambda a: self.store.prepare_ingest(title=a["title"], content=a["content"], domain=a.get("domain", "personal"), origin=a.get("origin"), approval_state=a.get("approval_state", "proposed"), actor=self.actor),
            "memory_submit_extraction": lambda a: self.store.submit_extraction(batch_id=a["batch_id"], items=a["items"], exclusions=a.get("exclusions"), actor=self.actor),
            "memory_verify_ingest": lambda a: self.store.verify_ingest(batch_id=a["batch_id"], approved=bool(a["approved"]), notes=a.get("notes", ""), actor=self.actor),
            "memory_commit_ingest": lambda a: self.store.commit_ingest(batch_id=a["batch_id"], actor=self.actor),
            "memory_approve": lambda a: self.store.approve_entity(a["entity_id"], actor=self.actor),
            "memory_archive": lambda a: self.store.archive_entity(a["entity_id"], reason=a.get("reason", ""), actor=self.actor),
            "memory_list_skills": lambda a: list_skills(),
            "memory_get_skill": lambda a: get_skill(a["name"]),
            "memory_export_markdown": lambda a: self.store.export_markdown(a["output_dir"], domains=a.get("domains")),
        }

    def handle(self, message: dict[str, Any]) -> dict[str, Any] | None:
        method = message.get("method")
        request_id = message.get("id")
        params = message.get("params") or {}
        try:
            if method == "initialize":
                result = {"protocolVersion": params.get("protocolVersion", "2025-06-18"),
                          "capabilities": {"tools": {}, "resources": {}, "prompts": {}},
                          "serverInfo": {"name": "substrate-memory-mcp", "title": "Substrate Memory", "version": "0.2.0", "icons": [{"src": "https://substrate-memory-mcp-youngtechyorg-5073s-projects.vercel.app/icon.svg", "mimeType": "image/svg+xml", "sizes": ["any"]}]}}
            elif method == "notifications/initialized":
                return None
            elif method == "ping":
                result = {}
            elif method == "tools/list":
                result = {"tools": TOOLS}
            elif method == "tools/call":
                name = params.get("name")
                if name not in self.handlers:
                    raise MemoryError(f"Unknown tool: {name}")
                value = self.handlers[name](params.get("arguments") or {})
                result = {"content": [{"type": "text", "text": json.dumps(value, ensure_ascii=False, indent=2)}],
                          "structuredContent": value if isinstance(value, dict) else {"results": value},
                          "isError": False}
            elif method == "resources/list":
                result = {"resources": [
                    {"uri": "substrate://categories", "name": "Substrate categories", "mimeType": "application/json"},
                    {"uri": "substrate://store/status", "name": "Store status", "mimeType": "application/json"}] +
                    [{"uri": f"skill://{s['name']}", "name": s["title"], "description": s["trigger"], "mimeType": "text/markdown"} for s in SKILLS]}
            elif method == "resources/read":
                uri = params.get("uri")
                if uri == "substrate://categories":
                    value = self.store.list_categories()
                elif uri == "substrate://store/status":
                    value = self.store.status()
                elif isinstance(uri, str) and uri.startswith("skill://"):
                    sk = get_skill(uri.removeprefix("skill://"))
                    result = {"contents": [{"uri": uri, "mimeType": "text/markdown", "text": sk["markdown"]}]}
                    return {"jsonrpc": "2.0", "id": request_id, "result": result}
                elif isinstance(uri, str) and uri.startswith("substrate://entity/"):
                    value = self.store.get_entity(uri.rsplit("/", 1)[-1])
                else:
                    raise MemoryError(f"Unknown resource: {uri}")
                result = {"contents": [{"uri": uri, "mimeType": "application/json",
                                        "text": json.dumps(value, ensure_ascii=False, indent=2)}]}
            elif method == "prompts/list":
                result = {"prompts": [
                    {"name": "ingest_memory", "description": "Ingest a source through prepare, extract, verify, commit"},
                    {"name": "recall_memory", "description": "Recall cited Substrate entities for a task"}] +
                    [{"name": s["name"], "description": s["trigger"]} for s in SKILLS]}
            elif method == "prompts/get":
                name = params.get("name")
                if name in {s["name"] for s in SKILLS}:
                    text = get_skill(name)["markdown"]
                else:
                    text = ("Use memory_prepare_ingest, extract entities with full source-unit coverage, "
                        "submit, verify separately, then commit. Never store secrets." if name == "ingest_memory"
                        else "Use memory_context_pack, cite entity IDs, and distinguish Confirmed from Proposed/Hypothesis.")
                result = {"description": name, "messages": [{"role": "user", "content": {"type": "text", "text": text}}]}
            else:
                return {"jsonrpc": "2.0", "id": request_id,
                        "error": {"code": -32601, "message": f"Method not found: {method}"}}
            return {"jsonrpc": "2.0", "id": request_id, "result": result}
        except Exception as exc:
            if method == "tools/call":
                return {"jsonrpc": "2.0", "id": request_id, "result": {
                    "content": [{"type": "text", "text": str(exc)}], "isError": True}}
            return {"jsonrpc": "2.0", "id": request_id,
                    "error": {"code": -32000, "message": str(exc)}}

    def serve_stdio(self) -> None:
        for line in sys.stdin:
            if not line.strip():
                continue
            try:
                message = json.loads(line)
            except json.JSONDecodeError as exc:
                print(json.dumps({"jsonrpc": "2.0", "id": None,
                                  "error": {"code": -32700, "message": str(exc)}}), flush=True)
                continue
            response = self.handle(message)
            if response is not None:
                print(json.dumps(response, ensure_ascii=False), flush=True)

def main() -> None:
    parser = argparse.ArgumentParser(description="Substrate Memory MCP Bridge (stdio MVP)")
    parser.add_argument("--db", default=os.environ.get("SUBSTRATE_MEMORY_DB", "substrate-memory.db"))
    parser.add_argument("--database-url", default=None,
                        help="PostgreSQL/Neon URL. Prefer DATABASE_URL or NEON_DATABASE_URL env vars.")
    parser.add_argument("--actor", default="mcp-client")
    args = parser.parse_args()
    store = (open_postgres_store(args.database_url)
             if args.database_url or os.environ.get("DATABASE_URL") or os.environ.get("NEON_DATABASE_URL")
             else Store(Path(args.db)))
    McpServer(store, actor=args.actor).serve_stdio()

if __name__ == "__main__":
    main()
