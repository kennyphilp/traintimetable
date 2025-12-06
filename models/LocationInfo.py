
from pydantic import BaseModel

class Xmlns(BaseModel):
    Count: int

class LocationInfo(BaseModel):
    id: str
    name: str
    Xmlns: Xmlns
