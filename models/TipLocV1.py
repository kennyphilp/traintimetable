from typing import Optional
from pydantic import BaseModel, Field


class TiplocV1(BaseModel):
    """Pydantic model representing a TiplocV1 object.

    Fields mirror the example JSON:
      {"TiplocV1":{
          "transaction_type":"Create",
          "tiploc_code":"ABGLELE",
          "nalco":"244800",
          "stanox":"40073",
          "crs_code":"AGL",
          "description":"ABERGELE & PENSN",
          "tps_description":"ABERGELE & PENSARN"
      }}
    """

    transaction_type: str = Field(..., description="Transaction type (Create/Update/Delete etc.)")
    tiploc_code: Optional[str] = Field(None, description="TIPLOC code")
    nalco: Optional[str] = Field(None, description="NALCO identifier (stored as string)")
    stanox: Optional[str] = Field(None, description="Stanox code")
    crs_code: Optional[str] = Field(None, description="CRS code")
    description: Optional[str] = Field(None, description="Human readable description")
    tps_description: Optional[str] = Field(None, description="TPS description")
    latitude: Optional[float] = Field(None, description="Latitude coordinate")
    longitude: Optional[float] = Field(None, description="Longitude coordinate")

    class Config:
        # Allow population by field name and ignore extra keys if present
        allow_population_by_field_name = True
        extra = "ignore"
