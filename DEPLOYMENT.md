# Deployment Guide

## Overview

The Medication Reminder application supports deployment across development, staging, and production environments using Docker and Kubernetes.

## Local Development

### Prerequisites

- Docker and Docker Compose installed
- PostgreSQL server running on your network (e.g., `192.168.1.100:5432`)
- Telegram bot token from @BotFather
- Network connectivity to PostgreSQL server from Docker containers

### Quick Start

```bash
# Clone repository
git clone https://github.com/yourusername/medication-reminder.git
cd Medication-Reminder

# Copy environment file
cp .env.example .env

# Update .env with your settings
# DATABASE_URL=postgresql://user:password@your-postgres-server:5432/medication_reminder
# TELEGRAM_BOT_TOKEN=your-telegram-token
# TELEGRAM_WEBHOOK_SECRET=your-webhook-secret

# Start services (API, Prometheus, Grafana only - no PostgreSQL container)
docker-compose up -d

# Run migrations on existing PostgreSQL
docker-compose exec api alembic upgrade head

# Access application
# API: http://localhost:8000
# Docs: http://localhost:8000/docs
# Grafana: http://localhost:3000 (admin/admin)
# Prometheus: http://localhost:9090
```

### Development Workflow

```bash
# View logs
docker-compose logs -f api

# Run migrations
docker-compose exec api alembic upgrade head

# Run tests
docker-compose exec api pytest

# Check database connectivity
docker-compose exec api python -c "from database import engine; engine.execute('SELECT 1')"

# Access database directly
psql -h your-postgres-server -U your-user -d medication_reminder
```

### Troubleshooting Connection Issues

If containers can't connect to your PostgreSQL server:

```bash
# 1. Check network connectivity from container
docker-compose exec api ping your-postgres-server

# 2. Verify PostgreSQL is listening on the right interface
ssh your-postgres-host
sudo netstat -tulpn | grep 5432

# 3. Check PostgreSQL configuration (postgresql.conf)
# listen_addresses should include your network or '*'

# 4. Check firewall rules
# Port 5432 should be open to Docker host

# 5. Test connection with psql inside container
docker-compose exec api psql -h your-postgres-server -U postgres -d medication_reminder -c "SELECT 1"
```

## Staging Deployment

### Prerequisites

- AWS account with RDS PostgreSQL instance
- Docker registry (ECR, Docker Hub, or GHCR)
- Kubernetes cluster (EKS, or similar)

### Setup

```bash
# 1. Build image
docker build -t medication-reminder:latest .

# 2. Push to registry
docker tag medication-reminder:latest your-registry/medication-reminder:latest
docker push your-registry/medication-reminder:latest

# 3. Deploy using docker-compose
cp .env.staging .env
docker-compose -f docker-compose.prod.yml up -d
```

### Environment Configuration

Edit `.env.staging`:
- Set `STAGING_DB_PASSWORD`
- Set `STAGING_SECRET_KEY`
- Set `STAGING_TELEGRAM_BOT_TOKEN`
- Configure CORS origins

## Production Deployment

### Architecture Recommendations

```
┌─────────────────┐
│  Load Balancer  │ (HTTPS/TLS)
│  (ALB/NLB)      │
└────────┬────────┘
         │
    ┌────┴─────────────┬─────────────┐
    │                  │             │
┌───▼─┐          ┌────▼──┐     ┌───▼──┐
│ API │          │  API  │ ... │ API  │ (Multiple replicas)
└───┬─┘          └────┬──┘     └───┬──┘
    │                 │             │
    └────────┬────────┴─────────────┘
             │
        ┌────▼──────────┐
        │  PostgreSQL   │ (RDS Multi-AZ)
        │  (Primary +   │
        │   Standby)    │
        └───────────────┘

        ┌────────────────────┐
        │  Prometheus/Grafana│
        │  AlertManager      │
        └────────────────────┘
```

### Kubernetes Deployment

```bash
# Create namespace
kubectl create namespace medication-reminder

# Create secrets
kubectl create secret generic db-credentials \
  --from-literal=password=$PROD_DB_PASSWORD \
  -n medication-reminder

kubectl create secret generic app-secrets \
  --from-literal=secret-key=$SECRET_KEY \
  --from-literal=telegram-token=$TELEGRAM_BOT_TOKEN \
  --from-literal=telegram-webhook=$TELEGRAM_WEBHOOK_SECRET \
  -n medication-reminder

# Deploy application
kubectl apply -f k8s/deployment.yml -n medication-reminder
kubectl apply -f k8s/service.yml -n medication-reminder
kubectl apply -f k8s/ingress.yml -n medication-reminder
```

### Configuration Management

**Secrets** (use AWS Secrets Manager, HashiCorp Vault, or Kubernetes secrets):
- Database password
- Secret key
- Telegram tokens
- API keys

**ConfigMaps** (use ConfigMap or environment files):
- Database URL
- Application environment
- Log level
- CORS origins
- Rate limit settings

### Database Setup

```bash
# 1. Create RDS PostgreSQL instance (Multi-AZ)
# 2. Create database
psql -h your-rds-endpoint.rds.amazonaws.com -U postgres
CREATE DATABASE medication_reminder;
\q

# 3. Run migrations
docker run --rm \
  -e DATABASE_URL=postgresql://user:pass@endpoint:5432/db \
  medication-reminder:latest \
  alembic upgrade head
```

### SSL/TLS Configuration

```nginx
# Example Nginx configuration
upstream medication_reminder {
    server api1:8000;
    server api2:8000;
    server api3:8000;
}

server {
    listen 443 ssl http2;
    server_name medication-reminder.example.com;

    ssl_certificate /etc/nginx/certs/cert.pem;
    ssl_certificate_key /etc/nginx/certs/key.pem;
    ssl_protocols TLSv1.2 TLSv1.3;

    location / {
        proxy_pass http://medication_reminder;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /health/ready {
        access_log off;
        proxy_pass http://medication_reminder;
    }

    location /metrics/prometheus {
        access_log off;
        proxy_pass http://medication_reminder;
        auth_basic "Metrics";
        auth_basic_user_file /etc/nginx/metrics.htpasswd;
    }
}

server {
    listen 80;
    server_name medication-reminder.example.com;
    return 301 https://$server_name$request_uri;
}
```

### Monitoring & Alerts

```bash
# Configure AlertManager to send to:
# - Slack: Set SLACK_WEBHOOK_URL
# - PagerDuty: Set PAGERDUTY_KEY
# - Email: Configure SMTP

# Update alertmanager.yml with your receivers
# Then reload: docker-compose up -d alertmanager
```

## CI/CD Pipeline

### GitHub Actions Workflow

1. **Tests** (on every push):
   - Run pytest with coverage
   - Lint with ruff
   - Type check with mypy
   - Upload coverage to CodeCov

2. **Build** (on push to main):
   - Build Docker image
   - Push to registry
   - Comment on PRs

3. **Deploy** (on git tag):
   - Deploy to production
   - Create GitHub release
   - Notify deployment

### Manual Release Process

```bash
# 1. Create release branch
git checkout -b release/v1.2.3

# 2. Update version and CHANGELOG
# 3. Commit and push
git add CHANGELOG.md
git commit -m "Release v1.2.3"
git push origin release/v1.2.3

# 4. Create pull request
gh pr create --title "Release v1.2.3"

# 5. After merge, create tag
git tag v1.2.3
git push origin v1.2.3

# GitHub Actions automatically deploys
```

## Health Checks & Monitoring

### Application Health

```bash
# Health check (database connectivity)
curl http://localhost:8000/health/health

# Readiness check (ready for traffic)
curl http://localhost:8000/health/ready

# Metrics (Prometheus format)
curl http://localhost:8000/metrics/prometheus
```

### Database Backups

```bash
# Automated daily backups (recommended RDS)
# Or manual backup:
pg_dump -h endpoint -U user -d medication_reminder > backup.sql

# Restore:
psql -h endpoint -U user -d medication_reminder < backup.sql
```

## Scaling

### Horizontal Scaling

```bash
# Docker Swarm
docker service scale medication_reminder_api=3

# Kubernetes
kubectl scale deployment medication-reminder-api --replicas=3 -n medication-reminder
```

### Database Scaling

- **Reads**: Use read replicas
- **Writes**: Use connection pooling (PgBouncer)
- **Storage**: Use AWS RDS auto-scaling

## Troubleshooting

### Common Issues

**Container won't start**
```bash
docker logs medication-reminder-api
```

**Database connection failed**
```bash
# Check connection string
# Verify database is running
# Check security groups/firewall
```

**High memory usage**
```bash
# Adjust connection pool
# Check for memory leaks
# Monitor with prometheus
```

**Slow queries**
```bash
# Enable slow query log
# Check indexes
# Review query plans
```

## Rollback Procedure

```bash
# 1. Identify previous version
git log --oneline | head -5

# 2. Revert deployment
git revert HEAD
git push origin main

# 3. GitHub Actions deploys previous version
# Or manual rollback:
docker-compose -f docker-compose.prod.yml \
  pull --image-name medication-reminder:previous-tag
docker-compose -f docker-compose.prod.yml up -d
```

## Security Checklist

- [ ] All secrets in environment variables, not in code
- [ ] HTTPS/TLS enabled
- [ ] Database backups enabled
- [ ] Monitoring and alerts configured
- [ ] Rate limiting enabled
- [ ] CORS properly configured
- [ ] SQL injection prevention via ORM
- [ ] Regular dependency updates
- [ ] Security scanning enabled (Dependabot, etc.)
- [ ] Access logs enabled
- [ ] Encryption in transit (TLS) and at rest

## Support

For deployment issues, check:
- Application logs
- Docker logs
- Database logs
- Prometheus metrics
- Grafana dashboards
- AlertManager
