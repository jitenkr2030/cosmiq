# Cosmiq - Astrological Intelligence Platform

Cosmiq is an advanced astrological intelligence platform that combines traditional astrology with modern machine learning techniques to provide personalized insights, predictions, and compatibility analysis.

## Features

- **Birth Chart Generation**: Create detailed astrological birth charts using precise astronomical calculations
- **Predictive Analytics**: ML-powered predictions for life events and trends
- **Compatibility Analysis**: Compare astrological compatibility between individuals
- **AI-Powered Chat**: AstroGPT - An AI assistant specialized in astrological guidance
- **Journal System**: Track and analyze personal astrological patterns over time
- **Real-time Transits**: Monitor current planetary positions and their effects

## Architecture

The platform consists of:

- **Backend**: FastAPI with SQLAlchemy, Celery for background tasks
- **Frontend**: React with TypeScript, Vite build system
- **ML Pipeline**: Custom feature extraction and prediction models
- **Infrastructure**: Kubernetes-ready with Terraform provisioning

## Quick Start

### Prerequisites

- Python 3.9+
- Node.js 16+
- Docker (optional)
- Poetry (for Python dependency management)

### Setup

1. Clone the repository
2. Set up the backend:
   ```bash
   cd backend
   poetry install
   ```
3. Set up the frontend:
   ```bash
   cd frontend
   npm install
   ```
4. Initialize the database:
   ```bash
   ./scripts/init_db.sh
   ```

### Development

Start the backend:
```bash
cd backend
poetry run uvicorn app.main:app --reload
```

Start the frontend:
```bash
cd frontend
npm run dev
```

## Documentation

- [API Reference](docs/api-reference.md)
- [Data Schema](docs/data-schema.md)
- [ML Models](docs/ml-models.md)
- [Deployment Guide](docs/deployment-guide.md)

## License

This project is licensed under the MIT License - see the LICENSE file for details.