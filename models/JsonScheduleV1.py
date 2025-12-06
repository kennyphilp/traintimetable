
"""JsonScheduleV1 Pydantic models.

Assumptions
-----------
1. Identifiers, codes, and HHMM time fields are modelled as strings to
   preserve leading zeros and non-numeric characters.
2. Dates are parsed to `datetime.date` where the format is `YYYY-MM-DD`.
3. Unknown/extra fields should be safely ignoListred (`extra='ignore'`).
4. The input is a JSON string with a single top-level key: "JsonScheduleV1".

Compatible with Pydantic v2. If you are on Pydantic v1, replace
`model_dump()` with `dict()` and move `model_config` to an inner `Config`.
"""

from __future__ import annotations

from datetime import date
from typing import List, Optional

from pydantic import BaseModel, Field, ConfigDict


class NewScheduleSegment(BaseModel):
    """Represents the optional new schedule segment."""

    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    traction_class: Optional[str] = Field(default=None, description="Traction class")
    uic_code: Optional[str] = Field(default=None, description="UIC code")


class ScheduleLocation(BaseModel):
    """Single location record in the schedule."""

    model_config = ConfigDict(populate_by_name=True, extra="ignore")
    location_type: Optional[str] = Field(default=None, description="LO/LI/LT")
    record_identity: Optional[str] = Field(default=None, description="Record id")
    tiploc_code: Optional[str] = Field(default=None, description="TIPLOC code")
    tiploc_instance: Optional[str] = Field(default=None, description="TIPLOC instance")

    arrival: Optional[str] = Field(default=None, description="Arrival HHMM")
    public_arrival: Optional[str] = Field(default=None, description="Public arrival")
    departure: Optional[str] = Field(default=None, description="Departure HHMM/H")
    public_departure: Optional[str] = Field(default=None, description="Public departure")
    pass_: Optional[str] = Field(default=None, alias="pass", description="Pass HHMM")

    platform: Optional[str] = Field(default=None, description="Platform")
    line: Optional[str] = Field(default=None, description="Line")
    path: Optional[str] = Field(default=None, description="Path")

    engineering_allowance: Optional[str] = Field(default=None)
    pathing_allowance: Optional[str] = Field(default=None)
    performance_allowance: Optional[str] = Field(default=None)






class ScheduleSegment(BaseModel):
    """Core schedule segment describing service characteristics."""

    model_config = ConfigDict(populate_by_name=True, extra="ignore")
    CIF_train_uid: Optional[str] = Field(default=None)
    schedule_start_date: Optional[str] = Field(default=None)
    schedule_end_date: Optional[str] = Field(default=None)

    signalling_id: Optional[str] = Field(default=None, description="Reporting number")
    CIF_train_category: Optional[str] = Field(default=None)
    CIF_headcode: Optional[str] = Field(default=None)
    CIF_course_indicator: Optional[int] = Field(default=None)
    CIF_train_service_code: Optional[str] = Field(default=None)
    CIF_business_sector: Optional[str] = Field(default=None)
    CIF_power_type: Optional[str] = Field(default=None)
    CIF_timing_load: Optional[str] = Field(default=None)
    CIF_speed: Optional[str] = Field(default=None)
    CIF_operating_characteristics: Optional[str] = Field(default=None)
    CIF_train_class: Optional[str] = Field(default=None)
    CIF_sleepers: Optional[str] = Field(default=None)
    CIF_reservations: Optional[str] = Field(default=None)
    CIF_connection_indicator: Optional[str] = Field(default=None)
    CIF_catering_code: Optional[str] = Field(default=None)
    CIF_service_branding: Optional[str] = Field(default=None)

    schedule_location: List[ScheduleLocation] = Field(default_factory=list)


class JsonScheduleV1(BaseModel):
    """Top-level schedule model matching the provided payload."""

    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    CIF_bank_holiday_running: Optional[str] = Field(default=None)
    CIF_stp_indicator: Optional[str] = Field(default=None)
    CIF_train_uid: Optional[str] = Field(default=None)
    applicable_timetable: Optional[str] = Field(default=None)
    atoc_code: Optional[str] = Field(default=None)

    new_schedule_segment: Optional[NewScheduleSegment] = Field(default=None)

    schedule_days_runs: Optional[str] = Field(default=None)

    schedule_end_date: Optional[date] = Field(default=None)
    schedule_start_date: Optional[date] = Field(default=None)

    schedule_segment: Optional[ScheduleSegment] = Field(default=None)

    train_status: Optional[str] = Field(default=None)
    transaction_type: Optional[str] = Field(default=None)


class JsonSchedulePayload(BaseModel):
    """Wrapper for a payload with a top-level 'JsonScheduleV1' key.
    Avoids name clash by using an internal attribute and aliasing the JSON key.
    """

    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    json_schedule_v1: JsonScheduleV1 = Field(
        ..., alias="JsonScheduleV1", description="Contained JsonScheduleV1 object"
    )


def parse_json_schedule_v1(json_str: str) -> JsonScheduleV1:
    """Parse a JSON string and return the inner `JsonScheduleV1` model."""
    import json
    payload = json.loads(json_str)
    if "JsonScheduleV1" not in payload:
        raise KeyError("Input JSON must contain a top-level 'JsonScheduleV1' key.")
    wrapper = JsonSchedulePayload(**payload)
    return wrapper.json_schedule_v1


if __name__ == "__main__":
    # smoke test
    raw = '{"JsonScheduleV1": {"CIF_stp_indicator": "P", "CIF_train_uid": "L47979", "applicable_timetable": "Y", "atoc_code": "SW", "new_schedule_segment": {"traction_class": "", "uic_code": ""}, "schedule_days_runs": "0000001", "schedule_end_date": "2025-12-07", "schedule_segment": {"signalling_id": "1S34", "CIF_train_category": "XX", "CIF_headcode": "7334", "CIF_course_indicator": 1, "CIF_train_service_code": "24671205", "CIF_business_sector": "??", "CIF_power_type": "EMU", "CIF_speed": "100", "schedule_location": [{"location_type": "LO", "record_identity": "LO", "tiploc_code": "WOKING", "departure": "1152", "public_departure": "1152", "platform": "3", "line": "SL"}]}, "schedule_start_date": "2025-05-18", "train_status": "P", "transaction_type": "Create"}}'
    s = parse_json_schedule_v1(raw)
    print(s.model_dump())
