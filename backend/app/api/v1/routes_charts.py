from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.db.session import get_db
from app.models.base import User, Chart
from app.schemas.chart_schema import ChartCreate, ChartResponse, ChartUpdate
from app.api.deps import get_current_user
from app.services.chart_engine import ChartEngine

router = APIRouter()


@router.post("/", response_model=ChartResponse)
async def create_chart(
    chart: ChartCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new astrological chart"""
    # Check user's chart limit
    chart_count = db.query(Chart).filter(Chart.user_id == current_user.id).count()
    if chart_count >= current_user.max_charts:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Maximum number of charts ({current_user.max_charts}) reached"
        )
    
    # Calculate chart data
    chart_engine = ChartEngine()
    try:
        chart_data = chart_engine.calculate_chart(
            birth_date=chart.birth_date,
            birth_time=chart.birth_time,
            birth_place=chart.birth_place,
            chart_type=chart.chart_type
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to calculate chart: {str(e)}"
        )
    
    # Create chart record
    db_chart = Chart(
        user_id=current_user.id,
        name=chart.name,
        chart_type=chart.chart_type,
        birth_date=chart.birth_date,
        birth_time=chart.birth_time,
        birth_place=chart.birth_place,
        chart_data=chart_data,
        is_primary=chart.is_primary
    )
    
    # If this is marked as primary, unmark other primary charts
    if chart.is_primary:
        db.query(Chart).filter(
            Chart.user_id == current_user.id,
            Chart.is_primary == True
        ).update({"is_primary": False})
    
    db.add(db_chart)
    db.commit()
    db.refresh(db_chart)
    
    return db_chart


@router.get("/", response_model=List[ChartResponse])
async def get_user_charts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 20
):
    """Get all charts for the current user"""
    charts = db.query(Chart).filter(
        Chart.user_id == current_user.id
    ).offset(skip).limit(limit).all()
    return charts


@router.get("/{chart_id}", response_model=ChartResponse)
async def get_chart(
    chart_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific chart"""
    chart = db.query(Chart).filter(
        Chart.id == chart_id,
        Chart.user_id == current_user.id
    ).first()
    
    if not chart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chart not found"
        )
    
    return chart


@router.put("/{chart_id}", response_model=ChartResponse)
async def update_chart(
    chart_id: int,
    chart_update: ChartUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a chart"""
    chart = db.query(Chart).filter(
        Chart.id == chart_id,
        Chart.user_id == current_user.id
    ).first()
    
    if not chart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chart not found"
        )
    
    # Update fields
    for field, value in chart_update.dict(exclude_unset=True).items():
        setattr(chart, field, value)
    
    # If this is marked as primary, unmark other primary charts
    if chart_update.is_primary:
        db.query(Chart).filter(
            Chart.user_id == current_user.id,
            Chart.id != chart_id,
            Chart.is_primary == True
        ).update({"is_primary": False})
    
    db.commit()
    db.refresh(chart)
    return chart


@router.delete("/{chart_id}")
async def delete_chart(
    chart_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a chart"""
    chart = db.query(Chart).filter(
        Chart.id == chart_id,
        Chart.user_id == current_user.id
    ).first()
    
    if not chart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chart not found"
        )
    
    db.delete(chart)
    db.commit()
    return {"message": "Chart deleted successfully"}


@router.get("/{chart_id}/transits")
async def get_chart_transits(
    chart_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
):
    """Get transit data for a chart"""
    chart = db.query(Chart).filter(
        Chart.id == chart_id,
        Chart.user_id == current_user.id
    ).first()
    
    if not chart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chart not found"
        )
    
    # Calculate transits
    chart_engine = ChartEngine()
    try:
        transits = chart_engine.calculate_transits(
            chart_data=chart.chart_data,
            start_date=start_date or datetime.now(),
            end_date=end_date or datetime.now().replace(year=datetime.now().year + 1)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to calculate transits: {str(e)}"
        )
    
    return {"transits": transits}