
# JsonAssociationV1.py
from __future__ import annotations

from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field, ConfigDict


class JsonAssociationV1(BaseModel):
    """
    Association record between a 'main' train and an 'assoc' train.

    Notes
    -----
    - Times are parsed as timezone-aware datetimes (from ISO 8601).
    - Fixed-width codes/flags are kept as strings to preserve exact formatting.
    """

    # Pydantic v2 config: ignore extras; allow alias-based population if needed
    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    # Core fields (all strings except datetimes)
    transaction_type: Optional[str] = Field(
        default=None, description="Transaction type (e.g., Create/Update/Delete)"
    )
    main_train_uid: Optional[str] = Field(
        default=None, description="UID of the main train"
    )
    assoc_train_uid: Optional[str] = Field(
        default=None, description="UID of the associated train"
    )

    assoc_start_date: Optional[datetime] = Field(
        default=None, description="Association start datetime (ISO 8601)"
    )
    assoc_end_date: Optional[datetime] = Field(
        default=None, description="Association end datetime (ISO 8601)"
    )

    assoc_days: Optional[str] = Field(
        default=None,
        description="Bitstring for days of operation (e.g., '0000010' for Saturday)",
    )

    category: Optional[str] = Field(
        default=None,
        description="Association category code (fixed-width string; may include spaces)",
    )
    date_indicator: Optional[str] = Field(
        default=None,
        description="Date indicator code (single char; space indicates default)",
    )
    location: Optional[str] = Field(
        default=None, description="TIPLOC or location code for the association"
    )
    base_location_suffix: Optional[str] = Field(
        default=None, description="Suffix for base location (if any)"
    )
    assoc_location_suffix: Optional[str] = Field(
        default=None, description="Suffix for associated location (if any)"
    )
    diagram_type: Optional[str] = Field(
        default=None, description="Diagram type code (e.g., 'T')"
    )
    CIF_stp_indicator: Optional[str] = Field(
        default=None, description="CIF short-term planning indicator"
    )


class JsonAssociationPayload(BaseModel):
    """
    Wrapper model for payloads with a top-level 'JsonAssociationV1' key.

    Uses an internal attribute name to avoid name clashes with the type,
    and an alias to keep the external JSON key unchanged.
    """

    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    json_association_v1: JsonAssociationV1 = Field(
        ..., alias="JsonAssociationV1", description="Contained JsonAssociationV1 object"
    )


def parse_json_association_v1(json_str: str) -> JsonAssociationV1:
    """
    Parse a JSON string containing a 'JsonAssociationV1' key and return the inner model.

    Raises
    ------
    KeyError
        If the top-level 'JsonAssociationV1' key is missing.
    json.JSONDecodeError
        If the input is not valid JSON.
    pydantic.ValidationError
        If field validation fails.
    """
    import json

    payload = json.loads(json_str)
    if "JsonAssociationV1" not in payload:
        raise KeyError("Input JSON must contain a top-level 'JsonAssociationV1' key.")
    wrapper = JsonAssociationPayload(**payload)
    return wrapper.json_association_v1


def parse_multiple_json_association_v1(blob: str) -> List[JsonAssociationV1]:
    """
    Parse multiple JSON objects separated by newlines (or any whitespace).

    Parameters
    ----------
    blob : str
        A string containing one or more JSON objects, e.g.:
        {"JsonAssociationV1": {...}}
        {"JsonAssociationV1": {...}}

    Returns
    -------
    List[JsonAssociationV1]
    """
    records: List[JsonAssociationV1] = []
    # Split on newlines that start with '{' to be robust to whitespace
    import re
    chunks = [c for c in re.split(r"\n(?={)", blob.strip()) if c.strip()]
    for chunk in chunks:
        records.append(parse_json_association_v1(chunk))
    return records


if __name__ == "__main__":
    # Example using your two records (newline-separated)
    blob = '''{"JsonAssociationV1":{"transaction_type":"Create","main_train_uid":"C74750","assoc_train_uid":"C75249","assoc_start_date":"2026-05-16T00:00:00Z","assoc_end_date":"2026-05-16T00:00:00Z","assoc_days":"0000010","category":"  ","date_indicator":" ","location":"NTNG","base_location_suffix":null,"assoc_location_suffix":null,"diagram_type":"T","CIF_stp_indicator":"C"}}
{"JsonAssociationV1":{"transaction_type":"Create","main_train_uid":"C75255","assoc_train_uid":"C74976","assoc_start_date":"2026-05-16T00:00:00Z","assoc_end_date":"2026-05-16T00:00:00Z","assoc_days":"0000010","category":"  ","date_indicator":" ","location":"CRDFCEN","base_location_suffix":null,"assoc_location_suffix":null,"diagram_type":"T","CIF_stp_indicator":"C"}}'''
    models = parse_multiple_json_association_v1(blob)
    for m in models:
        print(m.model_dump())
