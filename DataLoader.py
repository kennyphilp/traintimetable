import logging
import os
import sqlite3
from typing import List

from models.TocInfo import TocInfo
from models.TipLocV1 import TiplocV1
from models.JsonScheduleV1 import JsonScheduleV1, ScheduleSegment

from TocParser import TocParser
from TiplocParser import TiplocParser

logger = logging.getLogger(__name__)


class DataLoader:
    """Simple importer for TOC and TIPLOC information into an SQLite database."""

    def __init__(
        self, db_path: str = "database.db", db_schema_path: str = "database/create_tables.sql"
    ) -> None:
        """Initialize timetable importer.

        Args:
            db_path: Path to SQLite timetable database
        """
        self.db_path = db_path
        self.db_schema_path = db_schema_path
        self.db = sqlite3.connect(self.db_path)

    def get_db_Schema(self) -> str:
        """Return the embedded database schema as a string."""
        """Read it from the file database/create_tables.sql """
        if os.path.exists(self.db_schema_path):
            with open(self.db_schema_path, "r", encoding="utf-8") as fh:
                schema_sql = fh.read()
            return schema_sql
        else:
            """Throw and error if the schema file is missing"""
            raise FileNotFoundError(f"Database schema file not found: {self.db_schema_path}")
           

    def drop_table(self) -> None:
        """Drop the `tocs`, `tiplocs`, `train`, and `schedule` tables if they exist."""
        cursor = self.db.cursor()
        drop_sql_path = "database/drop_tables.sql"
        if os.path.exists(drop_sql_path):
            with open(drop_sql_path, "r", encoding="utf-8") as fh:
                drop_sql = fh.read()
            cursor.executescript(drop_sql)
        else:
            raise FileNotFoundError(f"Drop tables file not found: {drop_sql_path}")
        self.db.commit()
        logger.debug("Dropped tables `tocs`, `tiplocs`, `train`, and `schedule` (if they existed)")

    def create_table(self) -> None:
        """Create the `tocs` and `tiplocs` tables used to store records."""
        cursor = self.db.cursor()
        # Load schema from external file when available, otherwise fall back to embedded schema
        if os.path.exists(self.db_schema_path):
            with open(self.db_schema_path, "r", encoding="utf-8") as fh:
                schema_sql = fh.read()
            cursor.executescript(schema_sql)
        else:
            # Use executescript to allow multiple SQL statements in one string
            cursor.executescript(self.get_db_Schema())

        self.db.commit()

        logger.debug("Created tables `tocs`, `tiplocs`, `train`, and `schedule` (if missing)")

    def apply_enhancements(self) -> None:
        """Apply database enhancements like indexes, constraints, and views."""
        cursor = self.db.cursor()
        enhancements_path = os.path.join(os.path.dirname(self.db_schema_path), "enhancements.sql")
        if os.path.exists(enhancements_path):
            with open(enhancements_path, "r", encoding="utf-8") as fh:
                enhancements_sql = fh.read()
            cursor.executescript(enhancements_sql)
            self.db.commit()
            logger.debug("Applied database enhancements")
        else:
            logger.debug("Enhancements file not found, skipping enhancements")

    def insert_toc_info(self, toc_info: List[TocInfo]) -> None:
        """Insert multiple `TocInfo` models into the database.

        This method accepts Pydantic `TocInfo` objects and uses either the
        `Value` or `value` attribute for the description (to tolerate
        different model capitalisations).
        """
        cursor = self.db.cursor()
        inserted = 0
        for toc in toc_info:
            description = getattr(toc, "Value", None) or getattr(toc, "value", None)
            cursor.execute(
                "INSERT OR REPLACE INTO tocs (toc_id, description) VALUES (?, ?)",
                (getattr(toc, "toc", None), description),
            )
            inserted += 1
        self.db.commit()
        logger.debug("Inserted %d toc records", inserted)

    def insert_tiploc_info(
        self, tiploc_info: List[TiplocV1], batch_size: int = 500
    ) -> None:
        """Insert multiple `TiplocV1` models into the database."""
        cursor = self.db.cursor()

        # Build list of parameter tuples
        rows = [
            (
                getattr(tiploc, "tiploc_code", None),
                getattr(tiploc, "transaction_type", None),
                getattr(tiploc, "nalco", None),
                getattr(tiploc, "stanox", None),
                getattr(tiploc, "crs_code", None),
                getattr(tiploc, "description", None),
                getattr(tiploc, "tps_description", None),
                getattr(tiploc, "latitude", None),
                getattr(tiploc, "longitude", None),
            )
            for tiploc in tiploc_info
        ]

        if not rows:
            logger.debug("No tiploc records to insert")
            return

        insert_sql = (
            "INSERT OR REPLACE INTO tiplocs"
            " (tiploc_code, transaction_type, nalco, stanox, crs_code, description, tps_description, latitude, longitude)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"
        )

        total = 0
        for start in range(0, len(rows), batch_size):
            chunk = rows[start : start + batch_size]
            cursor.executemany(insert_sql, chunk)
            self.db.commit()
            total += len(chunk)

        logger.debug("Inserted %d tiploc records", total)

    def insert_train_info(
        self, train_info: List[JsonScheduleV1], batch_size: int = 500
    ) -> List[ScheduleSegment]:
        """Insert multiple `JsonScheduleV1` models into the database."""
        cursor = self.db.cursor()

        # Build list of parameter tuples
        rows = []
        schedules = []
        for schedule in train_info:
            segment = schedule.schedule_segment
            rows.append(
                (
                    getattr(schedule, "CIF_train_uid", None),
                    getattr(schedule, "CIF_bank_holiday_running", None),
                    getattr(schedule, "CIF_stp_indicator", None),
                    getattr(schedule, "applicable_timetable", None),
                    getattr(schedule, "atoc_code", None),
                    getattr(schedule, "schedule_days_runs", None),
                    getattr(schedule, "schedule_end_date", None),
                    getattr(schedule, "schedule_start_date", None),
                    getattr(schedule, "train_status", None),
                    getattr(schedule, "transaction_type", None),
                    getattr(segment, "signalling_id", None) if segment else None,
                    getattr(segment, "CIF_train_category", None) if segment else None,
                    getattr(segment, "CIF_headcode", None) if segment else None,
                    getattr(segment, "CIF_course_indicator", None) if segment else None,
                    getattr(segment, "CIF_train_service_code", None) if segment else None,
                    getattr(segment, "CIF_business_sector", None) if segment else None,
                    getattr(segment, "CIF_power_type", None) if segment else None,
                    getattr(segment, "CIF_timing_load", None) if segment else None,
                    getattr(segment, "CIF_speed", None) if segment else None,
                    getattr(segment, "CIF_operating_characteristics", None) if segment else None,
                    getattr(segment, "CIF_train_class", None) if segment else None,
                    getattr(segment, "CIF_sleepers", None) if segment else None,
                    getattr(segment, "CIF_reservations", None) if segment else None,
                    getattr(segment, "CIF_connection_indicator", None) if segment else None,
                    getattr(segment, "CIF_catering_code", None) if segment else None,
                    getattr(segment, "CIF_service_branding", None) if segment else None,
                )
            )
            if schedule.schedule_segment is not None:
                schedule.schedule_segment.CIF_train_uid = schedule.CIF_train_uid
                schedule.schedule_segment.schedule_start_date = schedule.schedule_start_date
                schedule.schedule_segment.schedule_end_date = schedule.schedule_end_date
                schedules.append(schedule.schedule_segment)

        if not rows:
            logger.debug("No train records to insert")
            return schedules

        insert_sql = (
            "INSERT OR REPLACE INTO train"
            " (CIF_train_uid, CIF_bank_holiday_running, CIF_stp_indicator, applicable_timetable,"
            " atoc_code, schedule_days_runs, schedule_end_date, schedule_start_date,"
            " train_status, transaction_type, signalling_id, CIF_train_category, CIF_headcode,"
            " CIF_course_indicator, CIF_train_service_code, CIF_business_sector, CIF_power_type,"
            " CIF_timing_load, CIF_speed, CIF_operating_characteristics, CIF_train_class,"
            " CIF_sleepers, CIF_reservations, CIF_connection_indicator, CIF_catering_code,"
            " CIF_service_branding)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"
        )

        total = 0
        for start in range(0, len(rows), batch_size):
            chunk = rows[start : start + batch_size]
            cursor.executemany(insert_sql, chunk)
            self.db.commit()
            total += len(chunk)

        logger.debug("Inserted %d train records", total)
        return schedules

    def insert_schedule_info(
        self, schedules: List[ScheduleSegment], batch_size: int = 500
    ) -> None:
        """Insert schedule locations for multiple trains into the database."""
        cursor = self.db.cursor()

        # Iterate across the ScheduleSegment list. If the segment has schedule_location entries,
        # extract them and build rows for insertion.
        rows = []
        for segment in schedules:
            for location in segment.schedule_location:
                rows.append(
                    (
                        segment.CIF_train_uid,
                        segment.schedule_start_date,
                        segment.schedule_end_date,
                        location.location_type,
                        location.record_identity,
                        location.tiploc_code,
                        location.tiploc_instance,
                        location.arrival,
                        location.public_arrival,
                        location.departure,
                        location.public_departure,
                        location.pass_,
                        location.platform,
                        location.line,
                        location.path,
                        location.engineering_allowance,
                        location.pathing_allowance,
                        location.performance_allowance,
                    )
                )
        if not rows:
            logger.debug("No schedule records to insert")
            return
        insert_sql = (
            "INSERT INTO schedule"
            " (CIF_train_uid, schedule_start_date, schedule_end_date, location_type, record_identity, tiploc_code, tiploc_instance,"
            " arrival, public_arrival, departure, public_departure, pass, platform, line, path,"
            " engineering_allowance, pathing_allowance, performance_allowance)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"
        )
        total = 0
        for start in range(0, len(rows), batch_size):
            chunk = rows[start : start + batch_size]
            cursor.executemany(insert_sql, chunk)
            self.db.commit()
            total += len(chunk)
        logger.debug("Inserted %d schedule records", total)


    def close(self) -> None:
        """Close the database connection."""
        self.db.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG)
    toc_parser = TocParser()
    tiploc_parser = TiplocParser()

    loader = DataLoader()

    loader.drop_table()
    loader.create_table()
    loader.apply_enhancements()
    loader.insert_toc_info(toc_parser.parse_file("datasources/TocList.json"))
    #loader.insert_toc_info(toc_parser.parse_file("datasources/toc-sample.json"))
    # parse_file on Tiploc parser returns a dict with key 'TiplocV1'
    parsed = tiploc_parser.parse_file("datasources/toc-full.json")
    loader.insert_tiploc_info(parsed.get("TiplocV1", []))
    schedules = loader.insert_train_info(parsed.get("JsonScheduleV1", []))
    loader.insert_schedule_info(schedules)
    loader.close()
