from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta

from app.db.session import get_db
from app.models.base import User, Chart, Prediction
from app.schemas.prediction_schema import PredictionCreate, PredictionResponse, PredictionRequest
from app.api.deps import get_current_user
from app.services.prediction_service import PredictionService

router = APIRouter()


@router.post("/", response_model=PredictionResponse)
async def create_prediction(
    prediction_request: PredictionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new prediction"""
    # Check user's daily prediction limit
    today = datetime.now().date()
    prediction_count = db.query(Prediction).filter(
        Prediction.user_id == current_user.id,
        Prediction.created_at >= today
    ).count()
    
    if prediction_count >= current_user.max_predictions_per_day:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Daily prediction limit ({current_user.max_predictions_per_day}) reached"
        )
    
    # Get user's primary chart
    primary_chart = db.query(Chart).filter(
        Chart.user_id == current_user.id,
        Chart.is_primary == True
    ).first()
    
    if not primary_chart:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No primary chart found. Please create and set a primary chart first."
        )
    
    # Generate prediction
    prediction_service = PredictionService()
    try:
        prediction_data = prediction_service.generate_prediction(
            chart_data=primary_chart.chart_data,
            prediction_type=prediction_request.prediction_type,
            time_frame=prediction_request.time_frame,
            focus_areas=prediction_request.focus_areas
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to generate prediction: {str(e)}"
        )
    
    # Create prediction record
    db_prediction = Prediction(
        user_id=current_user.id,
        chart_id=primary_chart.id,
        prediction_type=prediction_request.prediction_type,
        time_frame=prediction_request.time_frame,
        prediction_data=prediction_data,
        confidence_score=prediction_data.get("confidence_score", 0.0),
        focus_areas=prediction_request.focus_areas
    )
    
    db.add(db_prediction)
    db.commit()
    db.refresh(db_prediction)
    
    return db_prediction


@router.get("/", response_model=List[PredictionResponse])
async def get_user_predictions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 20,
    prediction_type: Optional[str] = None
):
    """Get all predictions for the current user"""
    query = db.query(Prediction).filter(Prediction.user_id == current_user.id)
    
    if prediction_type:
        query = query.filter(Prediction.prediction_type == prediction_type)
    
    predictions = query.order_by(Prediction.created_at.desc()).offset(skip).limit(limit).all()
    return predictions


@router.get("/{prediction_id}", response_model=PredictionResponse)
async def get_prediction(
    prediction_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific prediction"""
    prediction = db.query(Prediction).filter(
        Prediction.id == prediction_id,
        Prediction.user_id == current_user.id
    ).first()
    
    if not prediction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prediction not found"
        )
    
    return prediction


@router.delete("/{prediction_id}")
async def delete_prediction(
    prediction_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a prediction"""
    prediction = db.query(Prediction).filter(
        Prediction.id == prediction_id,
        Prediction.user_id == current_user.id
    ).first()
    
    if not prediction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prediction not found"
        )
    
    db.delete(prediction)
    db.commit()
    return {"message": "Prediction deleted successfully"}


@router.get("/types")
async def get_prediction_types():
    """Get available prediction types"""
    return {
        "types": [
            {"id": "general", "name": "General Life Overview", "description": "Overall life trends and themes"},
            {"id": "career", "name": "Career & Finance", "description": "Professional and financial predictions"},
            {"id": "relationships", "name": "Relationships", "description": "Love and partnership insights"},
            {"id": "health", "name": "Health & Wellness", "description": "Physical and mental health trends"},
            {"id": "spiritual", "name": "Spiritual Growth", "description": "Spiritual development and insights"}
        ]
    }


@router.get("/time-frames")
async def get_time_frames():
    """Get available time frames for predictions"""
    return {
        "time_frames": [
            {"id": "week", "name": "Next Week", "description": "7-day forecast"},
            {"id": "month", "name": "Next Month", "description": "30-day forecast"},
            {"id": "quarter", "name": "Next Quarter", "description": "3-month forecast"},
            {"id": "year", "name": "Next Year", "description": "12-month forecast"},
            {"id": "custom", "name": "Custom Range", "description": "Specify your own date range"}
        ]
    }