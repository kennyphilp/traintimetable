from pydantic import BaseModel

class Location(BaseModel):
    crs: str
    Value: str

