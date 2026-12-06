import os
import tempfile
import unittest
from datetime import date, timedelta

TEMP_DB = tempfile.NamedTemporaryFile(delete=False)
TEMP_DB.close()
os.environ["LIBRARY_DB_PATH"] = TEMP_DB.name

from app import create_app
from database import init_db, get_db
from services import calculate_due_date, calculate_fine


class LibraryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()
        cls.app = create_app()
        cls.app.config["TESTING"] = True
        cls.client = cls.app.test_client()

    def test_home_page(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_catalog_page(self):
        response = self.client.get("/books")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Война и мир".encode(), response.data)

    def test_issue_and_return_pages(self):
        self.assertEqual(self.client.get("/issue").status_code, 200)
        self.assertEqual(self.client.get("/returns").status_code, 200)

    def test_due_date(self):
        start = date(2026, 1, 1)
        self.assertEqual(calculate_due_date(start), date(2026, 1, 15))

    def test_fine_calculation(self):
        due = date(2026, 1, 1)
        self.assertEqual(calculate_fine(due, date(2026, 1, 4)), 30)
        self.assertEqual(calculate_fine(due, date(2025, 12, 31)), 0)

    def test_other_pages(self):
        for path in ("/debtors", "/popularity", "/statistics", "/report"):
            self.assertEqual(self.client.get(path).status_code, 200, path)


if __name__ == "__main__":
    unittest.main()
