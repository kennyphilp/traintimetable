import unittest
import sqlite3
import os
from DataLoader import DataLoader
from TocParser import TocParser
from TiplocParser import TiplocParser
from models.TocInfo import TocInfo
from models.TipLocV1 import TiplocV1
from models.JsonScheduleV1 import JsonScheduleV1


class TestDataLoader(unittest.TestCase):
    def setUp(self):
        self.loader = DataLoader(db_path=":memory:")
        self.loader.create_table()
        self.loader.apply_enhancements()

    def tearDown(self):
        self.loader.close()

    def test_drop_table(self):
        # Insert some data first
        cursor = self.loader.db.cursor()
        cursor.execute("INSERT INTO tocs (toc_id, description) VALUES ('test', 'Test TOC')")
        self.loader.db.commit()

        # Check table has data
        cursor.execute("SELECT COUNT(*) FROM tocs")
        self.assertEqual(cursor.fetchone()[0], 1)

        # Drop tables
        self.loader.drop_table()

        # Check tables are dropped (should not exist or be empty)
        with self.assertRaises(sqlite3.OperationalError):
            cursor.execute("SELECT COUNT(*) FROM tocs")

    def test_create_table(self):
        # Tables should be created in setUp
        cursor = self.loader.db.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        self.assertIn('tocs', tables)
        self.assertIn('tiplocs', tables)
        self.assertIn('train', tables)
        self.assertIn('schedule', tables)

    def test_insert_toc_info(self):
        toc_info = [
            TocInfo(toc="ZZ", Value="Test TOC 1"),
            TocInfo(toc="AA", Value="Test TOC 2")
        ]
        self.loader.insert_toc_info(toc_info)

        cursor = self.loader.db.cursor()
        cursor.execute("SELECT COUNT(*) FROM tocs")
        self.assertEqual(cursor.fetchone()[0], 2)

        cursor.execute("SELECT toc_id, description FROM tocs ORDER BY toc_id")
        rows = cursor.fetchall()
        self.assertEqual(rows[0], ('AA', 'Test TOC 2'))
        self.assertEqual(rows[1], ('ZZ', 'Test TOC 1'))

    def test_insert_tiploc_info(self):
        tiploc_parser = TiplocParser()
        parsed = tiploc_parser.parse_file("test/toc-sample-tiploc.json")
        tiploc_info = parsed.get("TiplocV1", [])
        self.loader.insert_tiploc_info(tiploc_info)

        cursor = self.loader.db.cursor()
        cursor.execute("SELECT COUNT(*) FROM tiplocs")
        count = cursor.fetchone()[0]
        self.assertEqual(count, 1000)

    def test_insert_train_info(self):
        # Load sample data from toc-sample-schedule.json
        tiploc_parser = TiplocParser()
        parsed = tiploc_parser.parse_file("test/toc-sample-schedule.json")
        train_info = parsed.get("JsonScheduleV1", [])

        schedules = self.loader.insert_train_info(train_info)

        cursor = self.loader.db.cursor()
        cursor.execute("SELECT COUNT(*) FROM train")
        count = cursor.fetchone()[0]
        self.assertEqual(count, 1000)

        # Check that schedules are returned
        self.assertEqual(len(schedules), 1000)

    def test_insert_schedule_info(self):
        # First insert some train info to get schedules
        tiploc_parser = TiplocParser()
        parsed = tiploc_parser.parse_file("test/toc-sample-schedule.json")
        train_info = parsed.get("JsonScheduleV1", [])
        schedules = self.loader.insert_train_info(train_info)

        self.loader.insert_schedule_info(schedules)

        cursor = self.loader.db.cursor()
        cursor.execute("SELECT COUNT(*) FROM schedule")
        count = cursor.fetchone()[0]
        # Should be more than 0
        self.assertGreater(count, 0)

    def test_close(self):
        self.loader.close()
        # Should not raise error, connection closed


if __name__ == '__main__':
    unittest.main()