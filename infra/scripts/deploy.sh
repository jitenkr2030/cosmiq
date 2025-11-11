#!/bin/bash

set -e

echo "Starting deployment process..."

# Build and push Docker images
echo "Building Docker images..."
docker build -t cosmiq/backend:latest ./backend
docker build -t cosmiq/frontend:latest ./frontend

# Push to registry (configure your registry)
echo "Pushing images to registry..."
docker push cosmiq/backend:latest
docker push cosmiq/frontend:latest

# Apply Kubernetes manifests
echo "Applying Kubernetes manifests..."
kubectl apply -f infra/k8s/configmap.yaml
kubectl apply -f infra/k8s/deployment.yaml
kubectl apply -f infra/k8s/service.yaml
kubectl apply -f infra/k8s/ingress.yaml

# Wait for deployments to be ready
echo "Waiting for deployments to be ready..."
kubectl wait --for=condition=available --timeout=300s deployment/cosmiq-backend
kubectl wait --for=condition=available --timeout=300s deployment/cosmiq-frontend
kubectl wait --for=condition=available --timeout=300s deployment/cosmiq-celery

# Run database migrations
echo "Running database migrations..."
kubectl exec -it deployment/cosmiq-backend -- alembic upgrade head

echo "Deployment completed successfully!"

# Get the status of all pods
echo "Pod status:"
kubectl get pods -l app=cosmiq