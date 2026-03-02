from pydantic import BaseModel, field_validator, Field, ConfigDict
from datetime import datetime
from typing import List
from fastapi import Form


class UserBase(BaseModel):

    first_name: str = Field(min_length=3, max_length=20)
    last_name: str = Field(min_length=3, max_length=20)

class UserCreate(UserBase):

    department_id: int

    @classmethod
    def as_form(cls, first_name: str = Form(...), last_name: str = Form(...), department: int = Form(...)):

        return cls(first_name=first_name, last_name=last_name, department_id=department)


class UserResponse(UserBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserScan(UserBase):

    embedding: List[float]

    @field_validator('embedding')
    @classmethod
    def check_vector_length(cls, v):
        expected_length = 512
        if len(v) != expected_length:
            raise ValueError(f"Embedding must be exactly {expected_length} dimensions. Got {len(v)}")
        return v

class DepartmentCreate(BaseModel):

    name: str

    model_config = ConfigDict(from_attributes=True)