from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.db.session import get_db
from app.models.base import User, Chart, ChatSession, ChatMessage
from app.schemas.chat_schema import ChatMessageCreate, ChatMessageResponse, ChatSessionCreate, ChatSessionResponse
from app.api.deps import get_current_user
from app.services.chat_ai import ChatAI

router = APIRouter()


@router.post("/sessions", response_model=ChatSessionResponse)
async def create_chat_session(
    session: ChatSessionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new chat session"""
    # Import models here to avoid circular imports
    from app.models.chat import ChatSession
    
    # Get user's primary chart for context
    primary_chart = db.query(Chart).filter(
        Chart.user_id == current_user.id,
        Chart.is_primary == True
    ).first()
    
    db_session = ChatSession(
        user_id=current_user.id,
        title=session.title,
        chart_id=primary_chart.id if primary_chart else None,
        context_data={"chart_available": primary_chart is not None}
    )
    
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    
    return db_session


@router.get("/sessions", response_model=List[ChatSessionResponse])
async def get_chat_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 20
):
    """Get all chat sessions for the current user"""
    from app.models.chat import ChatSession
    
    sessions = db.query(ChatSession).filter(
        ChatSession.user_id == current_user.id
    ).order_by(ChatSession.created_at.desc()).offset(skip).limit(limit).all()
    return sessions


@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
async def get_chat_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific chat session"""
    from app.models.chat import ChatSession
    
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    return session


@router.post("/sessions/{session_id}/messages", response_model=ChatMessageResponse)
async def send_chat_message(
    session_id: int,
    message: ChatMessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Send a message and get AI response"""
    from app.models.chat import ChatSession, ChatMessage
    
    # Verify session exists and belongs to user
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    # Create user message
    user_message = ChatMessage(
        session_id=session_id,
        role="user",
        content=message.content
    )
    db.add(user_message)
    db.commit()
    db.refresh(user_message)
    
    # Get AI response
    chat_ai = ChatAI()
    try:
        # Get conversation history
        conversation_history = db.query(ChatMessage).filter(
            ChatMessage.session_id == session_id
        ).order_by(ChatMessage.created_at.asc()).all()
        
        # Get chart context if available
        chart_context = None
        if session.chart_id:
            chart = db.query(Chart).filter(Chart.id == session.chart_id).first()
            if chart:
                chart_context = chart.chart_data
        
        ai_response = await chat_ai.get_response(
            message=message.content,
            conversation_history=conversation_history,
            chart_context=chart_context,
            session_context=session.context_data
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get AI response: {str(e)}"
        )
    
    # Create AI message
    ai_message = ChatMessage(
        session_id=session_id,
        role="assistant",
        content=ai_response["content"],
        metadata=ai_response.get("metadata", {})
    )
    db.add(ai_message)
    db.commit()
    db.refresh(ai_message)
    
    # Update session title if this is the first message
    message_count = db.query(ChatMessage).filter(ChatMessage.session_id == session_id).count()
    if message_count == 2:  # First user message + AI response
        session.title = message.content[:50] + "..." if len(message.content) > 50 else message.content
        db.commit()
    
    return ai_message


@router.get("/sessions/{session_id}/messages", response_model=List[ChatMessageResponse])
async def get_chat_messages(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all messages in a chat session"""
    from app.models.chat import ChatSession, ChatMessage
    
    # Verify session exists and belongs to user
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    messages = db.query(ChatMessage).filter(
        ChatMessage.session_id == session_id
    ).order_by(ChatMessage.created_at.asc()).all()
    
    return messages


@router.delete("/sessions/{session_id}")
async def delete_chat_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a chat session and all its messages"""
    from app.models.chat import ChatSession, ChatMessage
    
    # Verify session exists and belongs to user
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    # Delete all messages in the session
    db.query(ChatMessage).filter(ChatMessage.session_id == session_id).delete()
    
    # Delete the session
    db.delete(session)
    db.commit()
    
    return {"message": "Chat session deleted successfully"}