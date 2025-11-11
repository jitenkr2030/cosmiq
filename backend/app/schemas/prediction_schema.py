from pydantic import BaseModel, validator
from typing import Optional, List, Dict, Any


class PredictionRequest(BaseModel):
    prediction_type: str
    time_frame: str
    focus_areas: Optional[List[str]] = []
    
    @validator('prediction_type')
    def validate_prediction_type(cls, v):
        allowed_types = ['general', 'career', 'relationships', 'health', 'spiritual']
        if v not in allowed_types:
            raise ValueError(f'prediction_type must be one of {allowed_types}')
        return v
    
    @validator('time_frame')
    def validate_time_frame(cls, v):
        allowed_frames = ['week', 'month', 'quarter', 'year', 'custom']
        if v not in allowed_frames:
            raise ValueError(f'time_frame must be one of {allowed_frames}')
        return v


class PredictionBase(BaseModel):
    prediction_type: str
    time_frame: str
    prediction_data: Dict[str, Any]
    confidence_score: float
    focus_areas: Optional[List[str]] = []


class PredictionCreate(PredictionBase):
    pass


class PredictionResponse(PredictionBase):
    id: int
    user_id: int
    chart_id: int
    is_archived: bool
    created_at: str
    updated_at: str
    
    class Config:
        from_attributes = True


class PredictionSummary(BaseModel):
    id: int
    prediction_type: str
    time_frame: str
    confidence_score: float
    created_at: str
    summary: str