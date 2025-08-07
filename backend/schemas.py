# schemas.py
from pydantic import BaseModel

class State(BaseModel):
    id: int
    name: str
    class Config:
        orm_mode = True

class District(BaseModel):
    id: int
    name: str
    class Config:
        orm_mode = True

class SubDistrict(BaseModel):
    id: int
    name: str
    class Config:
        orm_mode = True

class Village(BaseModel):
    id: int
    name: str
    latitude: float
    longitude: float
    class Config:
        orm_mode = True
