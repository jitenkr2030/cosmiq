from pydantic import BaseModel, validator
from typing import Optional, List, Dict, Any
from datetime import date, time


class ChartBase(BaseModel):
    name: str
    chart_type: str
    birth_date: date
    birth_time: Optional[time] = None
    birth_place: str
    is_primary: bool = False


class ChartCreate(ChartBase):
    pass


class ChartUpdate(BaseModel):
    name: Optional[str] = None
    is_primary: Optional[bool] = None


class ChartResponse(ChartBase):
    id: int
    user_id: int
    chart_data: Dict[str, Any]
    created_at: str
    updated_at: str
    
    class Config:
        from_attributes = True


class TransitData(BaseModel):
    date: str
    planet: str
    position: Dict[str, float]
    aspect: Optional[str] = None
    orb: Optional[float] = None
    intensity: float
    description: str