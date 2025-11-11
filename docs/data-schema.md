# Data Schema

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    email VARCHAR UNIQUE NOT NULL,
    hashed_password VARCHAR NOT NULL,
    full_name VARCHAR,
    birth_date DATE,
    birth_time TIME,
    birth_place VARCHAR,
    is_active BOOLEAN DEFAULT TRUE,
    is_superuser BOOLEAN DEFAULT FALSE,
    max_charts INTEGER DEFAULT 100,
    max_predictions_per_day INTEGER DEFAULT 10,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Charts Table
```sql
CREATE TABLE charts (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    name VARCHAR NOT NULL,
    chart_type VARCHAR NOT NULL,
    birth_date DATE NOT NULL,
    birth_time TIME,
    birth_place VARCHAR NOT NULL,
    chart_data JSONB NOT NULL,
    is_primary BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Predictions Table
```sql
CREATE TABLE predictions (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    chart_id INTEGER REFERENCES charts(id),
    prediction_type VARCHAR NOT NULL,
    time_frame VARCHAR NOT NULL,
    prediction_data JSONB NOT NULL,
    confidence_score FLOAT DEFAULT 0.0,
    focus_areas JSONB,
    is_archived BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Journal Entries Table
```sql
CREATE TABLE journal_entries (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    chart_id INTEGER REFERENCES charts(id),
    title VARCHAR NOT NULL,
    content TEXT NOT NULL,
    entry_date DATE NOT NULL,
    mood VARCHAR,
    tags JSONB,
    astrological_context JSONB,
    analysis JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Chat Sessions Table
```sql
CREATE TABLE chat_sessions (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    chart_id INTEGER REFERENCES charts(id),
    title VARCHAR NOT NULL,
    context_data JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Chat Messages Table
```sql
CREATE TABLE chat_messages (
    id INTEGER PRIMARY KEY,
    session_id INTEGER REFERENCES chat_sessions(id),
    role VARCHAR NOT NULL,
    content TEXT NOT NULL,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Chart Data Structure

### Chart Data JSON Schema
```json
{
  "type": "natal",
  "birth_datetime": "1990-01-01T12:00:00Z",
  "birth_place": "New York, NY",
  "coordinates": {
    "latitude": 40.7128,
    "longitude": -74.0060,
    "altitude": 10
  },
  "planets": {
    "sun": {
      "longitude": 280.5,
      "latitude": 0.0,
      "distance": 1.0,
      "longitude_speed": 0.95,
      "retrograde": false
    },
    "moon": {
      "longitude": 45.2,
      "latitude": 3.2,
      "distance": 0.002,
      "longitude_speed": 12.3,
      "retrograde": false
    }
  },
  "houses": {
    "cusps": [0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330],
    "ascendant": 15.5,
    "midheaven": 75.2,
    "vertex": 180.3
  },
  "aspects": [
    {
      "planet1": "sun",
      "planet2": "moon",
      "type": "trine",
      "orb": 2.1,
      "exact": false
    }
  ],
  "house_system": "placidus",
  "julian_day": 2447892.0
}
```

## Prediction Data Structure

### Prediction Data JSON Schema
```json
{
  "type": "career",
  "time_frame": "month",
  "focus_areas": ["career", "finance"],
  "generated_at": "2024-01-01T00:00:00Z",
  "confidence_score": 0.85,
  "predictions": [
    {
      "area": "career",
      "prediction": "Positive developments expected",
      "confidence": 0.8,
      "interpretation": "Favorable alignment for career growth",
      "key_transits": [...],
      "timing": {
        "peak_periods": [...],
        "challenging_periods": [...]
      }
    }
  ],
  "transits": [
    {
      "date": "2024-01-15",
      "transiting_planet": "jupiter",
      "natal_planet": "sun",
      "aspect": "trine",
      "orb": 1.2,
      "intensity": 0.8,
      "description": "Favorable Jupiter-Sun trine"
    }
  ],
  "recommendations": [
    "Focus on professional development",
    "Network with colleagues"
  ],
  "timing": {
    "most_active_date": "2024-01-15",
    "intensity_curve": [...]
  }
}
```

## Journal Analysis Structure

### Journal Analysis JSON Schema
```json
{
  "themes": ["career", "personal_growth"],
  "emotions": ["reflective", "hopeful"],
  "patterns": ["reflective_questioning", "time_oriented"],
  "astrological_correlations": [
    {
      "planet": "jupiter",
      "aspect": "trine",
      "intensity": 0.7,
      "matching_themes": ["growth", "opportunity"],
      "correlation_strength": 0.8
    }
  ],
  "insights": [
    "Strong focus on career development",
    "Positive emotional state"
  ],
  "recommendations": [
    "Continue professional development efforts",
    "Maintain positive mindset"
  ],
  "mood_trend": "positive",
  "energy_level": "high"
}
```

## ML Features Structure

### Feature Vector Structure
```json
{
  "planetary_positions": {
    "sun_longitude": 280.5,
    "moon_longitude": 45.2,
    "mercury_longitude": 295.8,
    "venus_longitude": 310.2,
    "mars_longitude": 25.5,
    "jupiter_longitude": 180.3,
    "saturn_longitude": 300.8,
    "uranus_longitude": 45.5,
    "neptune_longitude": 330.2,
    "pluto_longitude": 270.5
  },
  "house_positions": {
    "house_1_cusp": 15.5,
    "house_2_cusp": 45.2,
    "house_3_cusp": 75.8,
    "house_4_cusp": 105.2,
    "house_5_cusp": 135.5,
    "house_6_cusp": 165.8,
    "house_7_cusp": 195.2,
    "house_8_cusp": 225.5,
    "house_9_cusp": 255.8,
    "house_10_cusp": 285.2,
    "house_11_cusp": 315.5,
    "house_12_cusp": 345.8,
    "ascendant": 15.5,
    "midheaven": 75.2
  },
  "aspects": {
    "aspect_conjunction_count": 3,
    "aspect_opposition_count": 2,
    "aspect_trine_count": 5,
    "aspect_square_count": 4,
    "aspect_sextile_count": 3,
    "average_orb": 2.5
  },
  "patterns": {
    "has_stellium": 1.0,
    "has_t_square": 0.0,
    "has_grand_trine": 1.0
  },
  "elements": {
    "fire": 0.3,
    "earth": 0.4,
    "air": 0.2,
    "water": 0.1
  },
  "modalities": {
    "cardinal": 0.3,
    "fixed": 0.4,
    "mutable": 0.3
  },
  "hemispheres": {
    "eastern": 0.6,
    "western": 0.4,
    "northern": 0.7,
    "southern": 0.3
  }
}
```