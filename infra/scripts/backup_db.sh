#!/bin/bash

set -e

BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="${BACKUP_DIR}/cosmiq_backup_${DATE}.sql"

echo "Creating database backup..."

# Create backup directory if it doesn't exist
mkdir -p $BACKUP_DIR

# Create database backup
pg_dump -h localhost -p 5432 -U cosmiq_user -d cosmiq > $BACKUP_FILE

# Compress backup
gzip $BACKUP_FILE

echo "Backup created: ${BACKUP_FILE}.gz"

# Upload to S3 (if AWS credentials are available)
if [ ! -z "$AWS_ACCESS_KEY_ID" ] && [ ! -z "$AWS_SECRET_ACCESS_KEY" ]; then
  echo "Uploading backup to S3..."
  aws s3 cp "${BACKUP_FILE}.gz" "s3://cosmiq-storage/backups/"
fi

# Keep only last 7 days of backups
find $BACKUP_DIR -name "cosmiq_backup_*.sql.gz" -mtime +7 -delete

echo "Backup process completed!"