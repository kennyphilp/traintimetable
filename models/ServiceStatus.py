
from pydantic import BaseModel
from typing import Optional

class Xmlns(BaseModel):
    Count: int

class ServiceStatus(BaseModel):
    code: int
    lateReason: Optional[str] = None
    cancReason: Optional[str] = None
    Xmlns: Xmlns