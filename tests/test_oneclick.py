import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from substrate_memory import Store
from substrate_memory.remote import OAuth
from substrate_memory.wsgi import application


def call_wsgi(path, method="GET", body=b"", env=None):
    environ = {"REQUEST_METHOD": method, "PATH_INFO": path, "QUERY_STRING": "",
               "CONTENT_LENGTH": str(len(body)), "wsgi.input": io.BytesIO(body),
               "HTTP_HOST": "memory.example.com", "wsgi.url_scheme": "https"}
    captured = {}
    def start_response(status, headers):
        captured["status"] = status
    with mock.patch.dict(os.environ, env or {}, clear=False):
        # Ensure a clean slate for the keys under test unless provided.
        for key in ("DATABASE_URL", "NEON_DATABASE_URL", "ADMIN_ACCESS_CODE",
                    "OAUTH_SIGNING_SECRET", "OWNER_NAME", "PUBLIC_BASE_URL"):
            if not env or key not in env:
                os.environ.pop(key, None)
        data = b"".join(application(environ, start_response))
    return captured["status"], data.decode()


class OneClickTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "memory.db"

    def tearDown(self):
        self.tmp.cleanup()

    def test_auto_secret_persists_across_instances(self):
        store = Store(self.db)
        first = OAuth(issuer="https://memory.example.com", signing_secret="",
                      access_code="code", store=store)
        second = OAuth(issuer="https://memory.example.com", signing_secret="short",
                       access_code="code", store=store)
        self.assertEqual(first.secret, second.secret)
        self.assertGreaterEqual(len(first.secret), 32)
        store.close()
        # Survives reopening the database (redeploy/restart).
        store2 = Store(self.db)
        third = OAuth(issuer="https://memory.example.com", signing_secret="",
                      access_code="code", store=store2)
        self.assertEqual(first.secret, third.secret)
        store2.close()

    def test_env_secret_wins(self):
        store = Store(self.db)
        oauth = OAuth(issuer="https://memory.example.com",
                      signing_secret="x" * 40, access_code="code", store=store)
        self.assertEqual(oauth.secret, b"x" * 40)
        store.close()

    def test_setup_page_and_owner_name(self):
        env = {"SUBSTRATE_MEMORY_DB": str(self.db), "ADMIN_ACCESS_CODE": "code",
               "OWNER_NAME": "Alex"}
        status, body = call_wsgi("/setup", env=env)
        self.assertTrue(status.startswith("200"))
        self.assertIn("Alex", body)
        self.assertIn("Database connected", body)
        self.assertIn("https://memory.example.com/mcp", body)
        self.assertIn("ChatGPT", body)
        status, body = call_wsgi("/", env=env)
        self.assertIn("Alex", body)
        self.assertNotIn("Somebody Else", body)

    def test_missing_admin_code_is_setup_state_not_crash(self):
        env = {"SUBSTRATE_MEMORY_DB": str(self.db)}
        status, body = call_wsgi("/setup", env=env)
        self.assertTrue(status.startswith("200"))
        self.assertIn("ADMIN_ACCESS_CODE", body)
        status, body = call_wsgi("/mcp", method="POST", body=b"{}", env=env)
        self.assertTrue(status.startswith("503"))
        self.assertIn("setup_required", body)
        status, body = call_wsgi("/health", env=env)
        self.assertTrue(status.startswith("200"))
        self.assertIn('"setup_required": true', body)


if __name__ == "__main__":
    unittest.main()
