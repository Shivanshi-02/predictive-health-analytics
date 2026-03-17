from typing import Optional
from pydantic import BaseModel, Field


class PatientBase(BaseModel):
    age: int = Field(ge=0, le=120)
    gender: str
    name: Optional[str] = None
    external_id: Optional[str] = None


class PatientCreate(PatientBase):
    pass


class PatientOut(PatientBase):
    id: int

    class Config:
        from_attributes = True

