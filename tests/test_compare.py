import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from substrate_memory import MemoryError, Store
from substrate_memory.cli import demo
from substrate_memory.mcp_server import McpServer
from substrate_memory.remote import OAuth, RemoteApp


class CompareTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = Store(Path(self.tmp.name) / "memory.db")
        demo(self.store)
        hits = self.store.search("Owner", domains=["personal"], limit=10)
        self.ids = [h["id"] for h in hits]
        assert len(self.ids) >= 2

    def tearDown(self):
        self.store.close()
        self.tmp.cleanup()

    def test_compare_two_entities(self):
        result = self.store.compare_entities(self.ids[:2], domains=["personal"])
        self.assertEqual([e["id"] for e in result["entities"]], self.ids[:2])
        comp = result["comparison"]
        self.assertIn("signals", comp)
        self.assertIn("precedence_hint", comp)
        self.assertEqual(set(comp["only_in"]), set(self.ids[:2]))
        for e in result["entities"]:
            self.assertIn("provenance", e)
            self.assertIn("body_markdown", e)

    def test_compare_validation(self):
        with self.assertRaises(MemoryError):
            self.store.compare_entities([self.ids[0]], domains=["personal"])
        with self.assertRaises(MemoryError):
            self.store.compare_entities([self.ids[0], self.ids[0]], domains=["personal"])
        with self.assertRaises(MemoryError):
            self.store.compare_entities(self.ids[:2] + ["XX-1", "XX-2", "XX-3"], domains=["personal"])

    def test_compare_domain_isolation_no_leak(self):
        with self.assertRaises(MemoryError):
            self.store.compare_entities(self.ids[:2], domains=["work-greenlight"])

    def test_compare_without_bodies(self):
        result = self.store.compare_entities(self.ids[:2], domains=["personal"], include_bodies=False)
        for e in result["entities"]:
            self.assertNotIn("body_markdown", e)
        self.assertIn("comparison", result)

    def test_mcp_tool_listed_and_callable(self):
        server = McpServer(self.store)
        tools = server.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        names = {t["name"] for t in tools["result"]["tools"]}
        self.assertIn("memory_compare", names)
        self.assertEqual(len(names), 16)
        call = server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                              "params": {"name": "memory_compare",
                                         "arguments": {"entity_ids": self.ids[:2], "domains": ["personal"]}}})
        self.assertFalse(call["result"]["isError"])

    def test_remote_read_scope_and_domain_enforcement(self):
        oauth = OAuth(issuer="https://memory.example.com",
                      signing_secret="x" * 40, access_code="code", store=self.store)
        app = RemoteApp(self.store, oauth)
        claims = {"scope": "memory:read domain:personal", "client_id": "test"}
        result = app.call_tool(claims, "memory_compare", {"entity_ids": self.ids[:2]})
        self.assertEqual(len(result["entities"]), 2)
        with self.assertRaises(MemoryError):
            app.call_tool({"scope": "domain:personal", "client_id": "test"},
                          "memory_compare", {"entity_ids": self.ids[:2]})
        with self.assertRaises(MemoryError):
            app.call_tool(claims, "memory_compare",
                          {"entity_ids": self.ids[:2], "domains": ["work-greenlight"]})


if __name__ == "__main__":
    unittest.main()
