from pydantic import BaseModel, EmailStr, validator
from typing import Optional, List
from datetime import date, time


class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None
    birth_date: Optional[date] = None
    birth_time: Optional[time] = None
    birth_place: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(UserBase):
    password: Optional[str] = None


class UserResponse(UserBase):
    id: int
    is_active: bool
    is_superuser: bool
    max_charts: int
    max_predictions_per_day: int
    created_at: str
    updated_at: str
    
    class Config:
        from_attributes = True