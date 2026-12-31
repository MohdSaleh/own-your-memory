import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from substrate_memory import MemoryError, Store
from substrate_memory.cli import demo
from substrate_memory.mcp_server import McpServer

class MvpTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.store = Store(self.root / "memory.db")

    def tearDown(self):
        self.store.close()
        self.tmp.cleanup()

    def test_demo_same_batch_links_search_and_export(self):
        result = demo(self.store)
        self.assertEqual(len(result["created"]), 3)
        hits = self.store.search("short final answers", domains=["personal"])
        self.assertEqual(hits[0]["category"], "Claims")
        graph = self.store.traverse([hits[0]["id"]], depth=1, domains=["personal"])
        self.assertTrue(any(e["category"] == "People" for e in graph["entities"]))
        exported = self.store.export_markdown(self.root / "export", domains=["personal"])
        self.assertEqual(exported["files"], 3)
        claim_files = list((self.root / "export" / "Claims").glob("CL-*.md"))
        self.assertIn("**Status:** Confirmed", claim_files[0].read_text())

    def test_coverage_and_secret_guards(self):
        prepared = self.store.prepare_ingest(title="x", content="One.\n\nTwo.")
        with self.assertRaises(MemoryError):
            self.store.submit_extraction(batch_id=prepared["batch_id"], items=[{
                "category": "Claims", "title": "One", "body_markdown": "## Claim\n\nOne.",
                "source_units": ["U0001"]}])
        with self.assertRaises(MemoryError):
            self.store.prepare_ingest(title="bad", content="api_key = abcdefghijklmnop")

    def test_update_preserves_id_and_domain_isolation(self):
        demo(self.store)
        claim = self.store.search("Example Project")[0]
        prepared = self.store.prepare_ingest(
            title="update", content="Example Project remains the top priority.",
            domain="personal", approval_state="approved")
        self.store.submit_extraction(batch_id=prepared["batch_id"], items=[{
            "category": claim["category"], "target_id": claim["id"], "title": claim["title"],
            "body_markdown": "## Project\n\nExample Project remains the owner's top project priority.",
            "status": "Confirmed", "confidence": "High", "source_units": ["U0001"]}])
        self.store.verify_ingest(batch_id=prepared["batch_id"], approved=True)
        result = self.store.commit_ingest(batch_id=prepared["batch_id"])
        self.assertEqual(result["updated"], [claim["id"]])
        self.assertEqual(self.store.get_entity(claim["id"])["version"], 2)
        with self.assertRaises(MemoryError):
            self.store.get_entity(claim["id"], domains=["work-greenlight"])

    def test_mcp_tools(self):
        server = McpServer(self.store)
        init = server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        self.assertEqual(init["result"]["serverInfo"]["name"], "substrate-memory-mcp")
        tools = server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = {t["name"] for t in tools["result"]["tools"]}
        self.assertTrue({"search", "fetch", "memory_prepare_ingest", "memory_commit_ingest"} <= names)
        call = server.handle({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                              "params": {"name": "memory_list_categories", "arguments": {}}})
        self.assertFalse(call["result"]["isError"])
        self.assertIn("Claims", call["result"]["content"][0]["text"])

    def test_stdio_subprocess(self):
        db = self.root / "stdio.db"
        proc = subprocess.run(
            [sys.executable, "-m", "substrate_memory.mcp_server", "--db", str(db)],
            input='{"jsonrpc":"2.0","id":1,"method":"tools/list"}\n',
            text=True, capture_output=True, timeout=10,
            cwd=Path(__file__).resolve().parents[1])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        response = json.loads(proc.stdout)
        self.assertTrue(response["result"]["tools"])

if __name__ == "__main__":
    unittest.main()
