import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from substrate_memory import Store
from substrate_memory.cli import demo
from substrate_memory.postgres import (
    migrate_sqlite_to_postgres, normalise_database_url, open_postgres_store,
    redacted_location, translate_sql)

class PostgresUnitTests(unittest.TestCase):
    def test_sql_translation(self):
        self.assertEqual(
            translate_sql("INSERT OR IGNORE INTO categories VALUES(?,?,?)"),
            "INSERT INTO categories VALUES(%s,%s,%s) ON CONFLICT DO NOTHING")
        self.assertEqual(translate_sql("SELECT * FROM entities WHERE id=?"),
                         "SELECT * FROM entities WHERE id=%s")

    def test_neon_url_requires_ssl_and_redacts_password(self):
        url = normalise_database_url("postgresql://user:secret@ep-test.aws.neon.tech/memory")
        self.assertIn("sslmode=require", url)
        self.assertNotIn("secret", redacted_location(url))

@unittest.skipUnless(os.environ.get("TEST_DATABASE_URL"), "TEST_DATABASE_URL not set")
class PostgresIntegrationTests(unittest.TestCase):
    def test_demo_search_migration_and_export(self):
        store = open_postgres_store(os.environ["TEST_DATABASE_URL"])
        try:
            result = demo(store)
            self.assertEqual(len(result["created"]), 3)
            self.assertEqual(store.status()["backend"], "postgresql")
            self.assertEqual(store.search("short final answers")[0]["category"], "Claims")
            with tempfile.TemporaryDirectory() as tmp:
                source = Store(Path(tmp) / "source.db")
                demo(source)
                # Target already has entities, so migration must refuse overwrite.
                with self.assertRaises(Exception):
                    migrate_sqlite_to_postgres(source, store)
                exported = store.export_markdown(Path(tmp) / "export")
                self.assertEqual(exported["files"], 3)
                source.close()
        finally:
            store.close()

if __name__ == "__main__":
    unittest.main()
