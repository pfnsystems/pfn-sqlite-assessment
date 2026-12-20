"""PFN independent demonstration: read-only inspection of an in-memory fixture."""
import sqlite3
import unittest

def fixture():
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript("""
        CREATE TABLE customers(id INTEGER PRIMARY KEY, name TEXT NOT NULL);
        CREATE TABLE requests(id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL REFERENCES customers(id),
            status TEXT NOT NULL);
        CREATE INDEX ix_requests_customer ON requests(customer_id);
    """)
    return db

def assess(db):
    # Table names are fixed by the synthetic fixture, not user input.
    columns = db.execute("PRAGMA table_info(requests)").fetchall()
    foreign_keys = db.execute("PRAGMA foreign_key_list(requests)").fetchall()
    indexes = db.execute("PRAGMA index_list(requests)").fetchall()
    return {"columns": [r[1] for r in columns],
            "references": [(r[2], r[3], r[4]) for r in foreign_keys],
            "indexes": [r[1] for r in indexes]}

class SchemaChecks(unittest.TestCase):
    def test_columns(self):
        with fixture() as db:
            self.assertEqual(assess(db)["columns"], ["id", "customer_id", "status"])
    def test_reference(self):
        with fixture() as db:
            self.assertEqual(assess(db)["references"], [("customers", "customer_id", "id")])
    def test_index(self):
        with fixture() as db:
            self.assertIn("ix_requests_customer", assess(db)["indexes"])
    def test_foreign_key_enforced(self):
        with fixture() as db:
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO requests VALUES(1,99,'open')")

if __name__ == "__main__":
    unittest.main(verbosity=2)
