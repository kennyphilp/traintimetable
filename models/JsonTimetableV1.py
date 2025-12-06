
# JsonTimetableV1.py
from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class Sender(BaseModel):
    """Sender/producer information for the timetable payload."""
    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    organisation: Optional[str] = Field(default=None, description="Owning org (e.g., Rockshore)")
    application: Optional[str] = Field(default=None, description="Source application (e.g., NTROD)")
    component: Optional[str] = Field(default=None, description="Component (e.g., SCHEDULE)")


class Metadata(BaseModel):
    """Metadata describing the payload type and sequence number."""
    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    type: Optional[str] = Field(default=None, description="Payload type (e.g., full)")
    sequence: Optional[int] = Field(default=None, description="Sequence number")


class JsonTimetableV1(BaseModel):
    """
    Timetable envelope model.

    Notes
    -----
    - `timestamp` is stored as an integer Unix epoch (seconds).
    - Use `timestamp_dt` property for a timezone-aware `datetime` view.
    """
    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    classification: Optional[str] = Field(default=None, description="Classification (e.g., public)")
    timestamp: Optional[int] = Field(default=None, description="Unix epoch (seconds)")
    owner: Optional[str] = Field(default=None, description="Data owner (e.g., Network Rail)")

    # Renamed attributes; keep original JSON keys via alias
    sender: Optional[Sender] = Field(default=None, alias="Sender", description="Sender details")
    metadata: Optional[Metadata] = Field(default=None, alias="Metadata", description="Metadata details")

    @property
    def timestamp_dt(self) -> Optional[datetime]:
        """Return `timestamp` as a UTC datetime, if available."""
        if self.timestamp is None:
            return None
        return datetime.fromtimestamp(self.timestamp, tz=timezone.utc)


class JsonTimetablePayload(BaseModel):
    """
    Wrapper model for a payload with a top-level 'JsonTimetableV1' key.

    Uses an internal attribute name (`json_timetable_v1`) to avoid
    name clashes with the type and keeps the external JSON key via alias.
    """
    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    json_timetable_v1: JsonTimetableV1 = Field(
        ..., alias="JsonTimetableV1", description="Contained JsonTimetableV1 object"
    )


def parse_json_timetable_v1(json_str: str) -> JsonTimetableV1:
    """
    Parse a JSON string containing a 'JsonTimetableV1' key and return the inner model.

    Raises
    ------
    KeyError
        If the top-level 'JsonTimetableV1' key is missing.
    json.JSONDecodeError
        If the input is not valid JSON.
    pydantic.ValidationError
        If field validation fails.
    """
    import json

    payload = json.loads(json_str)
    if "JsonTimetableV1" not in payload:
        raise KeyError("Input JSON must contain a top-level 'JsonTimetableV1' key.")
    wrapper = JsonTimetablePayload(**payload)
    return wrapper.json_timetable_v1


if __name__ == "__main__":
    raw = '{"JsonTimetableV1":{"classification":"public","timestamp":1764635500,"owner":"Network Rail","Sender":{"organisation":"Rockshore","application":"NTROD","component":"SCHEDULE"},"Metadata":{"type":"full","sequence":4943}}}'
    model = parse_json_timetable_v1(raw)
    print(model.model_dump())
    print("timestamp_dt:", model.timestamp_dt)
