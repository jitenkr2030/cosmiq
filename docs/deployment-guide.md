# Deployment Guide

## Overview

This guide covers the deployment of Cosmiq to production environments using Kubernetes and cloud infrastructure.

## Prerequisites

- Kubernetes cluster (EKS, GKE, or AKS)
- kubectl configured
- Docker installed
- Terraform installed
- AWS/GCP/Azure CLI (depending on cloud provider)
- Domain name for the application

## Infrastructure Setup

### 1. Cloud Infrastructure

#### AWS (Recommended)
```bash
# Initialize Terraform
cd infra/terraform
terraform init

# Plan infrastructure
terraform plan -out=tfplan

# Apply infrastructure
terraform apply tfplan
```

#### GCP
```bash
# Set up GCP project
gcloud config set project your-project-id

# Initialize Terraform
cd infra/terraform
terraform init -var-file=terraform.tfvars.gcp

# Plan and apply
terraform plan -var-file=terraform.tfvars.gcp -out=tfplan
terraform apply tfplan
```

### 2. Kubernetes Configuration

#### Cluster Setup
```bash
# Verify cluster connection
kubectl cluster-info

# Create namespaces
kubectl create namespace cosmiq
kubectl create namespace monitoring
```

#### Secrets Management
```bash
# Create database secret
kubectl create secret generic cosmiq-secrets \
  --from-literal=database-url="postgresql://user:pass@host:5432/cosmiq" \
  --from-literal=redis-url="redis://host:6379/0" \
  --from-literal=secret-key="your-secret-key" \
  --from-literal=openai-api-key="your-openai-key" \
  -n cosmiq
```

## Application Deployment

### 1. Build and Push Docker Images

#### Backend
```bash
# Build backend image
cd backend
docker build -t your-registry/cosmiq-backend:latest .

# Push to registry
docker push your-registry/cosmiq-backend:latest
```

#### Frontend
```bash
# Build frontend image
cd frontend
docker build -t your-registry/cosmiq-frontend:latest .

# Push to registry
docker push your-registry/cosmiq-frontend:latest
```

### 2. Deploy to Kubernetes

#### Apply Manifests
```bash
# Apply all manifests
kubectl apply -f infra/k8s/ -n cosmiq

# Apply ConfigMap
kubectl apply -f infra/k8s/configmap.yaml -n cosmiq

# Apply Deployments
kubectl apply -f infra/k8s/deployment.yaml -n cosmiq

# Apply Services
kubectl apply -f infra/k8s/service.yaml -n cosmiq

# Apply Ingress
kubectl apply -f infra/k8s/ingress.yaml -n cosmiq
```

#### Verify Deployment
```bash
# Check pod status
kubectl get pods -n cosmiq

# Check services
kubectl get svc -n cosmiq

# Check ingress
kubectl get ingress -n cosmiq
```

### 3. Database Setup

#### Run Migrations
```bash
# Get backend pod name
BACKEND_POD=$(kubectl get pods -n cosmiq -l app=cosmiq-backend -o jsonpath='{.items[0].metadata.name}')

# Run migrations
kubectl exec -it $BACKEND_POD -n cosmiq -- alembic upgrade head
```

#### Seed Data (Optional)
```bash
# Seed initial data
kubectl exec -it $BACKEND_POD -n cosmiq -- python scripts/seed_data.py
```

## Monitoring and Logging

### 1. Monitoring Setup

#### Prometheus and Grafana
```bash
# Install Prometheus
helm install prometheus prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --create-namespace

# Install Grafana dashboards
kubectl apply -f monitoring/grafana-dashboards.yaml
```

#### Application Metrics
```yaml
# Example metrics configuration in deployment
apiVersion: apps/v1
kind: Deployment
metadata:
  name: cosmiq-backend
spec:
  template:
    spec:
      containers:
      - name: backend
        ports:
        - containerPort: 8000
          name: metrics
        env:
        - name: PROMETHEUS_MULTIPROC_DIR
          value: /tmp
```

### 2. Logging Setup

#### EFK Stack
```bash
# Install Elasticsearch
helm install elasticsearch elastic/elasticsearch \
  --namespace logging \
  --create-namespace

# Install Kibana
helm install kibana elastic/kibana \
  --namespace logging \
  --create-namespace

# Install Fluentd
helm install fluentd fluent/fluentd \
  --namespace logging \
  --create-namespace
```

#### Structured Logging
```python
# Example logging configuration
import structlog
import logging

structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)
```

## Security Configuration

### 1. Network Security

#### Network Policies
```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: cosmiq-network-policy
  namespace: cosmiq
spec:
  podSelector: {}
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          name: ingress-nginx
  egress:
  - to: []
    ports:
    - protocol: TCP
      port: 5432
    - protocol: TCP
      port: 6379
```

#### TLS/SSL
```bash
# Install Cert-Manager
helm install cert-manager jetstack/cert-manager \
  --namespace cert-manager \
  --create-namespace

# Create ClusterIssuer
kubectl apply -f infra/cert-manager/cluster-issuer.yaml
```

### 2. Application Security

#### Environment Variables
```yaml
env:
  - name: ENVIRONMENT
    value: "production"
  - name: LOG_LEVEL
    value: "INFO"
  - name: CORS_ORIGINS
    value: "https://yourdomain.com"
  - name: RATE_LIMIT_REQUESTS
    value: "100"
  - name: RATE_LIMIT_WINDOW
    value: "60"
```

#### Security Headers
```python
# Example middleware for security headers
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response
```

## Scaling and Performance

### 1. Horizontal Pod Autoscaler

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: cosmiq-backend-hpa
  namespace: cosmiq
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: cosmiq-backend
  minReplicas: 3
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

### 2. Database Scaling

#### Read Replicas
```yaml
# Example for PostgreSQL read replicas
apiVersion: apps/v1
kind: Deployment
metadata:
  name: postgres-read-replica
spec:
  replicas: 2
  template:
    spec:
      containers:
      - name: postgres
        env:
        - name: POSTGRES_REPLICATION_MODE
          value: "slave"
```

#### Connection Pooling
```python
# Example connection pooling configuration
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=30,
    pool_timeout=30,
    pool_recycle=3600
)
```

## Backup and Recovery

### 1. Database Backups

#### Automated Backups
```yaml
# CronJob for database backups
apiVersion: batch/v1
kind: CronJob
metadata:
  name: database-backup
  namespace: cosmiq
spec:
  schedule: "0 2 * * *"  # Daily at 2 AM
  jobTemplate:
    spec:
      template:
        spec:
          containers:
          - name: backup
            image: your-registry/backup-tool:latest
            env:
            - name: DATABASE_URL
              valueFrom:
                secretKeyRef:
                  name: cosmiq-secrets
                  key: database-url
            - name: S3_BUCKET
              value: "your-backup-bucket"
          restartPolicy: OnFailure
```

### 2. Disaster Recovery

#### Backup Strategy
- **Database**: Daily full backups + hourly WAL logs
- **Files**: Weekly backups to S3/GCS
- **Configuration**: Version control + ConfigMaps/Secrets

#### Recovery Procedure
```bash
# Restore database from backup
kubectl exec -it backup-pod -- pg_restore -d cosmiq /backups/latest.dump

# Restore application configuration
kubectl apply -f infra/k8s/configmap.yaml
kubectl apply -f infra/k8s/secrets.yaml

# Restart applications
kubectl rollout restart deployment/cosmiq-backend
kubectl rollout restart deployment/cosmiq-frontend
```

## CI/CD Pipeline

### 1. GitHub Actions

#### Backend CI/CD
```yaml
name: Backend CI/CD
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    - name: Run tests
      run: |
        pytest --cov=app --cov-report=xml
    - name: Upload coverage
      uses: codecov/codecov-action@v3

  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
    - uses: actions/checkout@v3
    - name: Build and push Docker image
      run: |
        docker build -t your-registry/cosmiq-backend:${{ github.sha }} .
        docker push your-registry/cosmiq-backend:${{ github.sha }}
    - name: Deploy to Kubernetes
      run: |
        kubectl set image deployment/cosmiq-backend backend=your-registry/cosmiq-backend:${{ github.sha }}
```

### 2. ArgoCD (Optional)

#### Application Definition
```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: cosmiq
  namespace: argocd
spec:
  project: default
  source:
    repoURL: 'https://github.com/your-org/cosmiq.git'
    targetRevision: HEAD
    path: infra/k8s
  destination:
    server: 'https://kubernetes.default.svc'
    namespace: cosmiq
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
```

## Troubleshooting

### Common Issues

#### 1. Pod Not Starting
```bash
# Check pod status
kubectl describe pod <pod-name> -n cosmiq

# Check logs
kubectl logs <pod-name> -n cosmiq

# Check events
kubectl get events -n cosmiq
```

#### 2. Database Connection Issues
```bash
# Check database service
kubectl get svc -n cosmiq

# Test database connection
kubectl exec -it <backend-pod> -n cosmiq -- psql $DATABASE_URL -c "SELECT 1"
```

#### 3. High Memory Usage
```bash
# Check resource usage
kubectl top pods -n cosmiq

# Check pod limits
kubectl describe pod <pod-name> -n cosmiq | grep -A 10 "Limits"
```

### Performance Tuning

#### 1. Database Optimization
```sql
-- Add indexes for frequently queried columns
CREATE INDEX idx_charts_user_id ON charts(user_id);
CREATE INDEX idx_predictions_user_id ON predictions(user_id);
CREATE INDEX idx_journal_entries_user_id ON journal_entries(user_id);

-- Analyze query performance
EXPLAIN ANALYZE SELECT * FROM charts WHERE user_id = 1;
```

#### 2. Application Optimization
```python
# Enable response caching
@app.get("/api/v1/charts/", response_model=List[ChartResponse])
@cache(expire=300)  # Cache for 5 minutes
async def get_user_charts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    charts = db.query(Chart).filter(Chart.user_id == current_user.id).all()
    return charts
```

## Maintenance

### 1. Regular Updates

#### System Updates
```bash
# Update Kubernetes cluster
kubectl upgrade cluster

# Update Helm charts
helm repo update
helm upgrade prometheus prometheus-community/kube-prometheus-stack
```

#### Application Updates
```bash
# Update backend dependencies
cd backend
poetry update

# Update frontend dependencies
cd frontend
npm update
```

### 2. Monitoring Alerts

#### Configure Alerts
```yaml
# Example alert for high error rate
groups:
- name: cosmiq-alerts
  rules:
  - alert: HighErrorRate
    expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.1
    for: 5m
    labels:
      severity: warning
    annotations:
      summary: "High error rate detected"
      description: "Error rate is {{ $value }} errors per second"
```

### 3. Security Updates

#### Vulnerability Scanning
```bash
# Scan container images
trivy image your-registry/cosmiq-backend:latest

# Scan dependencies
cd backend
poetry check
cd frontend
npm audit
```

This deployment guide provides a comprehensive overview of deploying Cosmiq to production. Adjust the configurations based on your specific requirements and environment.