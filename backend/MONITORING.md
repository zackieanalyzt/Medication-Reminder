# Observability & Monitoring Guide

## Overview

The Medication Reminder application includes comprehensive monitoring and observability with Prometheus metrics, Grafana dashboards, and AlertManager alerting.

## Metrics Endpoint

Access metrics at:
```
GET /metrics/prometheus
```

Returns Prometheus-format metrics for scraping.

## Prometheus Metrics

### Application Metrics

**Request Metrics**:
- `app_requests_total{method, endpoint, status}` - Total HTTP requests
- `app_request_duration_seconds{method, endpoint}` - Request duration (histogram)
- `app_exceptions_total{exception_type}` - Total exceptions

### Medication Metrics

**Notification Metrics**:
- `medication_notifications_total{status}` - Notifications sent/failed/skipped
- `medication_notifications_latency_seconds` - Latency from scheduled to sent (histogram)

**Log Metrics**:
- `medication_logs_total{status}` - Logs created (taken/skipped/missed)
- `medication_adherence_rate{patient_id}` - Current adherence percentage

### Scheduler Metrics

**Job Metrics**:
- `medication_scheduler_jobs_total{job_name, status}` - Job executions
- `medication_scheduler_jobs_seconds{job_name}` - Job duration (histogram)
- `medication_scheduler_pending_count` - Pending reminders
- `scheduler_heartbeat_timestamp` - Last run timestamp

### Telegram Metrics

**API Metrics**:
- `telegram_api_requests_total{endpoint, status}` - API requests
- `telegram_api_request_duration_seconds{endpoint}` - API latency (histogram)

**Circuit Breaker**:
- `telegram_circuit_breaker_state` - 0=closed, 1=open
- `telegram_circuit_breaker_failures` - Consecutive failure count

### Database Metrics

**Query Metrics**:
- `database_queries_total{query_type, status}` - Query count
- `database_query_duration_seconds{query_type}` - Query latency (histogram)

**Connection Metrics**:
- `database_connection_pool_size` - Current pool connections
- `database_connection_pool_overflow` - Overflow count

### Failed Notification Metrics

- `failed_notifications_dlq_size` - Notifications in dead letter queue
- `failed_notifications_retries_total{result}` - Retry results (resolved/still_failed)

## Quick Start

### 1. Install Prometheus Client

```bash
pip install prometheus-client
```

Already in `requirements.txt`.

### 2. Start Prometheus, Grafana, and AlertManager

```bash
cd monitoring
docker-compose up -d
```

Services:
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (admin/admin)
- **AlertManager**: http://localhost:9093

### 3. Configure Grafana

1. Open http://localhost:3000
2. Login with admin/admin
3. Add Prometheus datasource
4. Import dashboard from `grafana-dashboard.json`

### 4. Configure Alerts

Edit `monitoring/alertmanager.yml` to configure:
- Email receivers
- Slack webhooks
- PagerDuty integration
- Custom notification channels

## Alert Rules

### Critical Alerts

**SchedulerNotRunning** (300s without run)
- Action: Check scheduler logs, restart if needed

**DatabaseConnectionFailure** (any failures)
- Action: Verify database connectivity, check logs

**FailedNotificationsDLQCritical** (>1000 in queue)
- Action: Investigate and manually trigger retry

### Warning Alerts

**HighNotificationFailureRate** (>10% for 10m)
- Action: Check Telegram API status, verify bot token

**TelegramCircuitBreakerOpen** (>2m)
- Action: Wait for auto-recovery or investigate failures

**FailedNotificationsDLQBacklog** (>100 for 10m)
- Action: Monitor and trigger manual retries if needed

**APIHighErrorRate** (>5% 5xx for 5m)
- Action: Check application logs, verify dependencies

**APIHighResponseTime** (p95 >5s for 5m)
- Action: Check database performance, scale if needed

**LowMedicationAdherence** (<50% for 1h)
- Action: Informational only - patient engagement alert

## Grafana Dashboards

### Default Dashboard Panels

1. **Request Rate** - Requests per minute
2. **API Response Time** - p95 latency
3. **5xx Error Rate** - API errors
4. **Notifications Sent** - Successful notifications
5. **Notification Failures** - Failed notifications
6. **Notification Latency** - Delivery time p95
7. **Scheduler Success Rate** - Job success %
8. **Scheduler Job Duration** - p95 latency
9. **Pending Medications** - Scheduled reminders awaiting send
10. **Telegram Request Rate** - API requests per second
11. **Telegram Failure Rate** - API error percentage
12. **Circuit Breaker State** - 0=closed, 1=open
13. **Database Query Rate** - Queries per second
14. **Database Latency** - p95 query duration
15. **DLQ Size** - Failed notifications backlog
16. **Adherence by Patient** - Per-patient adherence %

### Custom Dashboards

Create additional dashboards for:
- Per-endpoint latency breakdown
- Per-medication adherence trends
- Per-patient notification history
- Scheduler job breakdown by type

## Query Examples

### PromQL Queries

```promql
# Request rate (last 5 minutes)
rate(app_requests_total[5m])

# Error rate percentage
rate(app_requests_total{status=~"5.."}[5m]) / 
  rate(app_requests_total[5m])

# P95 API latency
histogram_quantile(0.95, 
  rate(app_request_duration_seconds_bucket[5m]))

# Notification success rate
rate(medication_notifications_total{status="sent"}[5m]) / 
  rate(medication_notifications_total[5m])

# Scheduler job success rate
rate(medication_scheduler_jobs_total{status="success"}[5m]) / 
  rate(medication_scheduler_jobs_total[5m])

# Circuit breaker failures
telegram_circuit_breaker_failures

# DLQ backlog
failed_notifications_dlq_size

# Average adherence
avg(medication_adherence_rate)
```

## Logging

### Structured Logging

All logs are output as JSON:

```json
{
  "timestamp": "2026-04-17T10:30:45.123456",
  "level": "INFO",
  "logger": "app.routers.patients",
  "message": "Created patient",
  "module": "patients",
  "function": "create_patient",
  "line": 42,
  "correlation_id": "abc123-def456"
}
```

### Correlation IDs

Every request gets a unique correlation ID via `X-Correlation-ID` header:

```bash
curl -H "X-Correlation-ID: my-trace-id" \
  http://localhost:8000/api/v1/patients
```

Trace requests across logs using correlation ID.

### Log Levels

Configure via `LOG_LEVEL` environment variable:
- `DEBUG` - Verbose debugging information
- `INFO` - General informational messages
- `WARNING` - Warning messages
- `ERROR` - Error messages
- `CRITICAL` - Critical errors

## Performance Tuning

### Prometheus Configuration

Edit `monitoring/prometheus.yml`:

```yaml
global:
  scrape_interval: 15s      # Scrape interval
  evaluation_interval: 15s  # Alert evaluation
```

### Retention Policy

```yaml
command:
  - '--storage.tsdb.retention.time=30d'  # Keep 30 days
```

### Sampling

For high-traffic applications, use sampling:

```python
from prometheus_client import Histogram

# Default: all requests
# For high traffic: bucket-based sampling
histogram = Histogram(
    'requests_duration',
    'Request duration',
    buckets=(0.1, 0.5, 1, 5)  # Less granular = lower cardinality
)
```

## Alerting Best Practices

### Alert Tuning

1. **Avoid Alert Fatigue**
   - Set appropriate thresholds
   - Use `for` clause to reduce flakiness
   - Suppress obvious non-issues

2. **Escalation Policies**
   - Critical → Immediate notification
   - Warning → Digest or routing
   - Info → Dashboard only

3. **On-Call Runbooks**
   - Document alert -> action mapping
   - Provide remediation steps
   - Include troubleshooting guides

### Example Slack Integration

```yaml
global_slack_api_url: 'https://hooks.slack.com/services/YOUR/WEBHOOK'

receivers:
  - name: 'critical'
    slack_configs:
      - channel: '#alerts-critical'
        title: '🚨 CRITICAL: {{ .GroupLabels.alertname }}'
        text: '{{ range .Alerts }}{{ .Annotations.description }}{{ end }}'
```

## Monitoring Dashboard Setup

### 1. Health Overview
- Application status (healthy/unhealthy)
- Database connectivity
- Scheduler running status
- Circuit breaker state

### 2. Performance Dashboard
- Request rate and latency
- Error rates (4xx, 5xx)
- Database query performance
- Telegram API performance

### 3. Business Metrics Dashboard
- Medications sent per hour
- Adherence trends
- Failed notifications trend
- Patient engagement metrics

### 4. Operational Dashboard
- Resource utilization
- Error logs
- Alert status
- Deployment info

## Troubleshooting

### Metrics Not Appearing

1. Check endpoint: `curl http://localhost:8000/metrics/prometheus`
2. Verify Prometheus config: http://localhost:9090/config
3. Check targets: http://localhost:9090/targets

### Alerts Not Firing

1. Check AlertManager config: http://localhost:9093
2. Verify rule evaluation: http://localhost:9090/rules
3. Check alert logs in Prometheus

### High Cardinality Issues

Avoid:
- `{endpoint="*"}` with unbounded values
- Per-user ID metrics without limits
- Timestamp values as labels

Use instead:
- Limited label values
- Buckets for histograms
- Recording rules for aggregation

## References

- [Prometheus Docs](https://prometheus.io/docs/)
- [Grafana Docs](https://grafana.com/docs/)
- [AlertManager Docs](https://prometheus.io/docs/alerting/alertmanager/)
- [PromQL Query Language](https://prometheus.io/docs/prometheus/latest/querying/basics/)
