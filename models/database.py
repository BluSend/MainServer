from pydantic import BaseModel, Field


class User(BaseModel):
    name: str
    roomNumber: str
    email: str

class UserStrict(BaseModel):
    name: str
    roomNumber: str
    userID: int
    email: str

class IDOnly(BaseModel):
    id: int

class Parcel(BaseModel):
    userID: int | None = None
    status: str | None = None
    tracking_id: int
    nAttempt: int | None = None
    compartment_number: int | None = Field(None, ge=0)
