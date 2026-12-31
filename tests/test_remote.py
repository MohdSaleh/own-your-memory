import base64
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from substrate_memory import Store
from substrate_memory.cli import demo
from substrate_memory.remote import OAuth, RemoteApp

class RemoteTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = Store(Path(self.tmp.name) / "memory.db")
        demo(self.store)
        prepared = self.store.prepare_ingest(title="work", content="Work Project is confidential.",
            domain="work-greenlight", approval_state="approved")
        self.store.submit_extraction(batch_id=prepared["batch_id"], items=[{
            "category": "Projects", "title": "Work Project",
            "body_markdown": "## Project\n\nWork Project is confidential.",
            "status": "Confirmed", "confidence": "High", "source_units": ["U0001"]}])
        self.store.verify_ingest(batch_id=prepared["batch_id"], approved=True)
        self.store.commit_ingest(batch_id=prepared["batch_id"])
        self.oauth = OAuth(issuer="https://memory.example.com",
                           signing_secret="x" * 40, access_code="test-code")
        self.app = RemoteApp(self.store, self.oauth)

    def tearDown(self):
        self.store.close(); self.tmp.cleanup()

    def token(self, scope):
        client = self.oauth.register_client({"redirect_uris": ["https://client.example/callback"]})
        verifier = "v" * 50
        challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
        code = self.oauth.issue_code(client_id=client["client_id"],
                                     redirect_uri="https://client.example/callback",
                                     scope=scope, code_challenge=challenge,
                                     code_challenge_method="S256")
        token = self.oauth.exchange_code({
            "code": code, "client_id": client["client_id"],
            "redirect_uri": "https://client.example/callback", "code_verifier": verifier})
        return self.oauth.verify_token(token["access_token"])

    def test_personal_read_only_scope(self):
        claims = self.token("memory:read domain:personal")
        hits = self.app.call_tool(claims, "search", {"query": "short final answer"})
        self.assertTrue(hits)
        with self.assertRaises(Exception):
            self.app.call_tool(claims, "search", {"query": "Work Project", "domains": ["work-greenlight"]})
        with self.assertRaises(Exception):
            self.app.call_tool(claims, "memory_prepare_ingest", {"title": "x", "content": "y"})

    def test_work_scope_and_mcp_tools_list(self):
        claims = self.token("memory:read memory:write domain:work-greenlight")
        hits = self.app.call_tool(claims, "search", {"query": "Work Project"})
        self.assertTrue(any(h["domain"] == "work-greenlight" for h in hits))
        response = self.app.handle_mcp(claims, {"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        names = {t["name"] for t in response["result"]["tools"]}
        self.assertIn("memory_prepare_ingest", names)
        self.assertNotIn("memory_approve", names)

if __name__ == "__main__":
    unittest.main()
