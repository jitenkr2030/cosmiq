#!/bin/bash

set -e

echo "Building frontend..."

cd frontend
npm run build

echo "Frontend build completed!"
echo "Build files are in the dist/ directory"