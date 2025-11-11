from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, date

from app.db.session import get_db
from app.models.base import User, Chart, JournalEntry
from app.schemas.journal_schema import JournalEntryCreate, JournalEntryResponse, JournalEntryUpdate
from app.api.deps import get_current_user
from app.services.journal_service import JournalService

router = APIRouter()


@router.post("/", response_model=JournalEntryResponse)
async def create_journal_entry(
    entry: JournalEntryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new journal entry"""
    # Import models here to avoid circular imports
    from app.models.journal import JournalEntry
    
    # Get user's primary chart for context
    primary_chart = db.query(Chart).filter(
        Chart.user_id == current_user.id,
        Chart.is_primary == True
    ).first()
    
    # Create journal entry
    db_entry = JournalEntry(
        user_id=current_user.id,
        title=entry.title,
        content=entry.content,
        entry_date=entry.entry_date or date.today(),
        mood=entry.mood,
        tags=entry.tags,
        chart_id=primary_chart.id if primary_chart else None,
        astrological_context=entry.astrological_context
    )
    
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    
    # Analyze entry for patterns
    journal_service = JournalService()
    try:
        analysis = journal_service.analyze_entry(
            entry=db_entry,
            chart_context=primary_chart.chart_data if primary_chart else None
        )
        
        # Update entry with analysis
        db_entry.analysis = analysis
        db.commit()
        db.refresh(db_entry)
    except Exception as e:
        # Don't fail the entry creation if analysis fails
        pass
    
    return db_entry


@router.get("/", response_model=List[JournalEntryResponse])
async def get_journal_entries(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 20,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    mood: Optional[str] = None,
    tag: Optional[str] = None
):
    """Get journal entries for the current user"""
    from app.models.journal import JournalEntry
    
    query = db.query(JournalEntry).filter(JournalEntry.user_id == current_user.id)
    
    if start_date:
        query = query.filter(JournalEntry.entry_date >= start_date)
    if end_date:
        query = query.filter(JournalEntry.entry_date <= end_date)
    if mood:
        query = query.filter(JournalEntry.mood == mood)
    if tag:
        query = query.filter(JournalEntry.tags.contains([tag]))
    
    entries = query.order_by(JournalEntry.entry_date.desc()).offset(skip).limit(limit).all()
    return entries


@router.get("/{entry_id}", response_model=JournalEntryResponse)
async def get_journal_entry(
    entry_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific journal entry"""
    from app.models.journal import JournalEntry
    
    entry = db.query(JournalEntry).filter(
        JournalEntry.id == entry_id,
        JournalEntry.user_id == current_user.id
    ).first()
    
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Journal entry not found"
        )
    
    return entry


@router.put("/{entry_id}", response_model=JournalEntryResponse)
async def update_journal_entry(
    entry_id: int,
    entry_update: JournalEntryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a journal entry"""
    from app.models.journal import JournalEntry
    
    entry = db.query(JournalEntry).filter(
        JournalEntry.id == entry_id,
        JournalEntry.user_id == current_user.id
    ).first()
    
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Journal entry not found"
        )
    
    # Update fields
    for field, value in entry_update.dict(exclude_unset=True).items():
        setattr(entry, field, value)
    
    db.commit()
    db.refresh(entry)
    
    # Re-analyze entry if content changed
    if entry_update.content:
        journal_service = JournalService()
        try:
            primary_chart = db.query(Chart).filter(
                Chart.user_id == current_user.id,
                Chart.is_primary == True
            ).first()
            
            analysis = journal_service.analyze_entry(
                entry=entry,
                chart_context=primary_chart.chart_data if primary_chart else None
            )
            
            entry.analysis = analysis
            db.commit()
            db.refresh(entry)
        except Exception as e:
            # Don't fail the update if analysis fails
            pass
    
    return entry


@router.delete("/{entry_id}")
async def delete_journal_entry(
    entry_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a journal entry"""
    from app.models.journal import JournalEntry
    
    entry = db.query(JournalEntry).filter(
        JournalEntry.id == entry_id,
        JournalEntry.user_id == current_user.id
    ).first()
    
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Journal entry not found"
        )
    
    db.delete(entry)
    db.commit()
    return {"message": "Journal entry deleted successfully"}


@router.get("/analytics/mood-trends")
async def get_mood_trends(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    days: int = 30
):
    """Get mood trends over time"""
    from app.models.journal import JournalEntry
    
    start_date = date.today() - timedelta(days=days)
    
    entries = db.query(JournalEntry).filter(
        JournalEntry.user_id == current_user.id,
        JournalEntry.entry_date >= start_date
    ).order_by(JournalEntry.entry_date.asc()).all()
    
    # Group by mood and date
    mood_data = {}
    for entry in entries:
        date_str = entry.entry_date.isoformat()
        if date_str not in mood_data:
            mood_data[date_str] = {}
        
        if entry.mood:
            mood_data[date_str][entry.mood] = mood_data[date_str].get(entry.mood, 0) + 1
    
    return {"mood_trends": mood_data}


@router.get("/analytics/common-themes")
async def get_common_themes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    days: int = 90
):
    """Get common themes in journal entries"""
    from app.models.journal import JournalEntry
    
    start_date = date.today() - timedelta(days=days)
    
    entries = db.query(JournalEntry).filter(
        JournalEntry.user_id == current_user.id,
        JournalEntry.entry_date >= start_date
    ).all()
    
    # Extract themes from analysis
    themes = {}
    for entry in entries:
        if entry.analysis and "themes" in entry.analysis:
            for theme in entry.analysis["themes"]:
                themes[theme] = themes.get(theme, 0) + 1
    
    # Sort by frequency
    sorted_themes = sorted(themes.items(), key=lambda x: x[1], reverse=True)
    
    return {"common_themes": sorted_themes[:10]}  # Top 10 themes