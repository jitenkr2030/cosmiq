#!/bin/bash

set -e

echo "Initializing database..."

# Wait for database to be ready
until pg_isready -h localhost -p 5432 -U cosmiq_user -d cosmiq; do
  echo "Waiting for database to be ready..."
  sleep 2
done

# Run database migrations
cd backend
poetry run alembic upgrade head

# Create initial admin user
poetry run python -c "
from app.core.security import get_password_hash
from app.db.session import SessionLocal
from app.models.user import User

db = SessionLocal()
try:
    admin_user = db.query(User).filter(User.email == 'admin@cosmiq.com').first()
    if not admin_user:
        admin_user = User(
            email='admin@cosmiq.com',
            hashed_password=get_password_hash('admin123'),
            full_name='Admin User',
            is_active=True,
            is_superuser=True
        )
        db.add(admin_user)
        db.commit()
        print('Admin user created successfully')
    else:
        print('Admin user already exists')
finally:
    db.close()
"

echo "Database initialization completed!"