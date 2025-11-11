from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, JSON, ForeignKey, Date, Time, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    birth_date = Column(Date)
    birth_time = Column(Time)
    birth_place = Column(String)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    max_charts = Column(Integer, default=100)
    max_predictions_per_day = Column(Integer, default=10)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    charts = relationship("Chart", back_populates="user")
    predictions = relationship("Prediction", back_populates="user")
    journal_entries = relationship("JournalEntry", back_populates="user")
    chat_sessions = relationship("ChatSession", back_populates="user")
    compatibility_reports = relationship("Compatibility", back_populates="user")


class Chart(Base):
    __tablename__ = "charts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    chart_type = Column(String, nullable=False)
    birth_date = Column(Date, nullable=False)
    birth_time = Column(Time)
    birth_place = Column(String, nullable=False)
    chart_data = Column(JSON, nullable=False)
    is_primary = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="charts")
    predictions = relationship("Prediction", back_populates="chart")
    journal_entries = relationship("JournalEntry", back_populates="chart")
    chat_sessions = relationship("ChatSession", back_populates="chart")
    compatibility_reports_as_chart1 = relationship("Compatibility", foreign_keys="Compatibility.chart1_id", back_populates="chart1")
    compatibility_reports_as_chart2 = relationship("Compatibility", foreign_keys="Compatibility.chart2_id", back_populates="chart2")


class Prediction(Base):
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    chart_id = Column(Integer, ForeignKey("charts.id"), nullable=False)
    prediction_type = Column(String, nullable=False)
    time_frame = Column(String, nullable=False)
    prediction_data = Column(JSON, nullable=False)
    confidence_score = Column(Float, default=0.0)
    focus_areas = Column(JSON)
    is_archived = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="predictions")
    chart = relationship("Chart", back_populates="predictions")


class JournalEntry(Base):
    __tablename__ = "journal_entries"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    chart_id = Column(Integer, ForeignKey("charts.id"))
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    entry_date = Column(Date, nullable=False)
    mood = Column(String)
    tags = Column(JSON)
    astrological_context = Column(JSON)
    analysis = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="journal_entries")
    chart = relationship("Chart", back_populates="journal_entries")


class ChatSession(Base):
    __tablename__ = "chat_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    chart_id = Column(Integer, ForeignKey("charts.id"))
    title = Column(String, nullable=False)
    context_data = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="chat_sessions")
    chart = relationship("Chart", back_populates="chat_sessions")
    chat_messages = relationship("ChatMessage", back_populates="session")


class ChatMessage(Base):
    __tablename__ = "chat_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id"), nullable=False)
    role = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    message_metadata = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    session = relationship("ChatSession", back_populates="chat_messages")


class Compatibility(Base):
    __tablename__ = "compatibility"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    chart1_id = Column(Integer, ForeignKey("charts.id"), nullable=False)
    chart2_id = Column(Integer, ForeignKey("charts.id"), nullable=False)
    relationship_type = Column(String, nullable=False)
    compatibility_score = Column(Float)
    analysis_data = Column(JSON, nullable=False)
    strengths = Column(JSON)
    challenges = Column(JSON)
    recommendations = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="compatibility_reports")
    chart1 = relationship("Chart", foreign_keys=[chart1_id], back_populates="compatibility_reports_as_chart1")
    chart2 = relationship("Chart", foreign_keys=[chart2_id], back_populates="compatibility_reports_as_chart2")


class Event(Base):
    __tablename__ = "events"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    chart_id = Column(Integer, ForeignKey("charts.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text)
    event_date = Column(Date, nullable=False)
    event_type = Column(String, nullable=False)
    astrological_signature = Column(JSON)
    intensity = Column(Float)
    categories = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User")
    chart = relationship("Chart")