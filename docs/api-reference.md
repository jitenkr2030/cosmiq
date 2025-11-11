# API Reference

## Authentication

### Register User
```http
POST /api/v1/users/register
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "password123",
  "full_name": "John Doe",
  "birth_date": "1990-01-01",
  "birth_time": "12:00:00",
  "birth_place": "New York, NY"
}
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "full_name": "John Doe",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Login
```http
POST /api/v1/users/login
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "full_name": "John Doe"
  }
}
```

## Charts

### Create Chart
```http
POST /api/v1/charts/
```

**Request Body:**
```json
{
  "name": "Birth Chart",
  "chart_type": "natal",
  "birth_date": "1990-01-01",
  "birth_time": "12:00:00",
  "birth_place": "New York, NY",
  "is_primary": true
}
```

**Response:**
```json
{
  "id": 1,
  "user_id": 1,
  "name": "Birth Chart",
  "chart_type": "natal",
  "birth_date": "1990-01-01",
  "birth_place": "New York, NY",
  "chart_data": {
    "planets": {...},
    "houses": {...},
    "aspects": [...]
  },
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Get User Charts
```http
GET /api/v1/charts/
```

**Response:**
```json
[
  {
    "id": 1,
    "name": "Birth Chart",
    "chart_type": "natal",
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

### Get Chart Transits
```http
GET /api/v1/charts/{chart_id}/transits?start_date=2024-01-01&end_date=2024-01-31
```

**Response:**
```json
{
  "transits": [
    {
      "date": "2024-01-15",
      "planet": "jupiter",
      "aspect": "trine",
      "intensity": 0.8,
      "description": "Favorable Jupiter transit"
    }
  ]
}
```

## Predictions

### Create Prediction
```http
POST /api/v1/predictions/
```

**Request Body:**
```json
{
  "prediction_type": "career",
  "time_frame": "month",
  "focus_areas": ["career", "finance"]
}
```

**Response:**
```json
{
  "id": 1,
  "user_id": 1,
  "chart_id": 1,
  "prediction_type": "career",
  "time_frame": "month",
  "prediction_data": {
    "predictions": [...],
    "transits": [...],
    "recommendations": [...]
  },
  "confidence_score": 0.85,
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Get User Predictions
```http
GET /api/v1/predictions/?prediction_type=career
```

**Response:**
```json
[
  {
    "id": 1,
    "prediction_type": "career",
    "time_frame": "month",
    "confidence_score": 0.85,
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

## Chat

### Create Chat Session
```http
POST /api/v1/chat/sessions
```

**Request Body:**
```json
{
  "title": "Career Guidance"
}
```

**Response:**
```json
{
  "id": 1,
  "user_id": 1,
  "title": "Career Guidance",
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Send Message
```http
POST /api/v1/chat/sessions/{session_id}/messages
```

**Request Body:**
```json
{
  "content": "What does my chart say about my career prospects?"
}
```

**Response:**
```json
{
  "id": 1,
  "session_id": 1,
  "role": "assistant",
  "content": "Based on your chart...",
  "metadata": {
    "response_type": "advice",
    "topics": ["career"],
    "confidence": 0.9
  },
  "created_at": "2024-01-01T00:00:00Z"
}
```

## Journal

### Create Journal Entry
```http
POST /api/v1/journal/
```

**Request Body:**
```json
{
  "title": "Reflections on Career",
  "content": "Today I was thinking about my career path...",
  "mood": "reflective",
  "tags": ["career", "personal"]
}
```

**Response:**
```json
{
  "id": 1,
  "user_id": 1,
  "title": "Reflections on Career",
  "content": "Today I was thinking about my career path...",
  "mood": "reflective",
  "tags": ["career", "personal"],
  "analysis": {
    "themes": ["career"],
    "emotions": ["reflective"],
    "insights": ["Career focus detected"]
  },
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Get Journal Analytics
```http
GET /api/v1/journal/analytics/mood-trends?days=30
```

**Response:**
```json
{
  "mood_trends": {
    "2024-01-01": {
      "happy": 2,
      "reflective": 1
    },
    "2024-01-02": {
      "energetic": 3,
      "focused": 1
    }
  }
}
```