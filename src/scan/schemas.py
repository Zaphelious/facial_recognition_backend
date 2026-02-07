from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import List

class UserBase(BaseModel):
    first_name: str
    last_name: str

class UserCreate(UserBase):

    embedding: List[float]

    @field_validator('embedding')
    def check_vector_length(cls, v):
        expected_length = 512
        if len(v) != expected_length:
            raise ValueError(f"Embedding must be exactly {expected_length} dimensions. Got {len(v)}")
        return v

class UserResponse(UserBase):
    id: int
    created_at: datetime

    class Config:
        # This tells Pydantic to read data even if it's an ORM object (SQLAlchemy)
        from_attributes = True


class AttendanceLogCreate(BaseModel):
    user_id: int
    type: str

    @field_validator('type')
    def check_type(cls, v):
        if v not in ["IN", "OUT"]:
            raise ValueError('Type must be strictly "IN" or "OUT"')
        return v


class AttendanceLogResponse(AttendanceLogCreate):
    id: int
    timestamp: datetime

    class Config:
        from_attributes = True