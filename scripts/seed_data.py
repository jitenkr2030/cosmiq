#!/usr/bin/env python3
"""
Script to seed database with sample data
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from datetime import datetime, date, time
import json

from app.core.config import settings
from app.core.security import get_password_hash
from app.models.base import Base
from app.models.user import User
from app.models.chart import Chart
from app.models.prediction import Prediction
from app.models.journal import JournalEntry

def create_sample_data():
    """Create sample data for development"""
    engine = create_engine(settings.DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Create sample users
        users = []
        for i in range(5):
            user = User(
                email=f"user{i+1}@example.com",
                hashed_password=get_password_hash("password123"),
                full_name=f"User {i+1}",
                birth_date=date(1990, 1, i+1),
                birth_time=time(12, 0),
                birth_place=f"City {i+1}",
                is_active=True,
                is_superuser=(i == 0),
                max_charts=100,
                max_predictions_per_day=10
            )
            db.add(user)
            users.append(user)
        
        db.commit()
        
        # Create sample charts
        charts = []
        for i, user in enumerate(users):
            chart = Chart(
                user_id=user.id,
                name=f"Birth Chart {i+1}",
                chart_type="natal",
                birth_date=user.birth_date,
                birth_time=user.birth_time,
                birth_place=user.birth_place,
                chart_data={
                    "planets": {
                        "sun": {"longitude": 45.2, "latitude": 1.5, "retrograde": False},
                        "moon": {"longitude": 120.8, "latitude": 3.2, "retrograde": False},
                        "mercury": {"longitude": 30.5, "latitude": 0.8, "retrograde": True}
                    },
                    "houses": {
                        "cusps": [0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330],
                        "ascendant": 15.5,
                        "midheaven": 75.2
                    },
                    "aspects": [
                        {"planet1": "sun", "planet2": "moon", "type": "trine", "orb": 2.1}
                    ]
                },
                is_primary=True
            )
            db.add(chart)
            charts.append(chart)
        
        db.commit()
        
        # Create sample predictions
        for i, (user, chart) in enumerate(zip(users, charts)):
            prediction = Prediction(
                user_id=user.id,
                chart_id=chart.id,
                prediction_type="general",
                time_frame="month",
                prediction_data={
                    "predictions": [
                        {
                            "area": "career",
                            "prediction": "Positive developments in career",
                            "confidence": 0.8,
                            "timing": "Mid-month"
                        }
                    ],
                    "transits": [
                        {
                            "date": "2024-01-15",
                            "planet": "jupiter",
                            "aspect": "trine",
                            "intensity": 0.7
                        }
                    ],
                    "recommendations": ["Focus on professional development"]
                },
                confidence_score=0.8,
                focus_areas=["career", "relationships"]
            )
            db.add(prediction)
        
        db.commit()
        
        # Create sample journal entries
        for i, user in enumerate(users):
            entry = JournalEntry(
                user_id=user.id,
                chart_id=charts[i].id if i < len(charts) else None,
                title=f"Journal Entry {i+1}",
                content=f"This is a sample journal entry for user {i+1}. Today I felt reflective about my life path and future goals.",
                entry_date=date.today(),
                mood="reflective",
                tags=["personal", "growth"],
                astrological_context={
                    "moon_phase": "waxing",
                    "current_transits": ["venus_trine_mars"]
                },
                analysis={
                    "themes": ["personal_growth"],
                    "emotions": ["reflective"],
                    "insights": ["Period of self-discovery"]
                }
            )
            db.add(entry)
        
        db.commit()
        
        print("Sample data created successfully!")
        print(f"Created {len(users)} users")
        print(f"Created {len(charts)} charts")
        print(f"Created {len(users)} predictions")
        print(f"Created {len(users)} journal entries")
        
    except Exception as e:
        print(f"Error creating sample data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_sample_data()