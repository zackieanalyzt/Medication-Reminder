# Error Handling & Resilience Guide

## Overview

The application includes comprehensive error handling and resilience patterns to ensure reliability under failure conditions.

## Custom Exceptions

All application errors inherit from `ApplicationException` with specific error codes and HTTP status codes.

### Exception Hierarchy

```
ApplicationException (base)
├── ValidationException (422)
├── ResourceNotFoundException (404)
├── DatabaseException (500)
├── TelegramException (503)
│   └── CircuitBreakerOpenException (503)
├── TimeoutException (504)
├── RateLimitException (429)
├── AuthenticationException (401)
└── AuthorizationException (403)
```

### Usage

```python
from exceptions import ResourceNotFoundException, ValidationException

# Raise specific exception
if not patient:
    raise ResourceNotFoundException("Patient", patient_id)

# Validation
if age < 0:
    raise ValidationException("Age must be positive")
```

## Error Response Format

All errors return consistent JSON structure:

```json
{
  "error": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "Patient not found (ID: 123)",
    "path": "/api/v1/patients/123"
  }
}
```

## Resilience Patterns

### 1. Circuit Breaker

Prevents cascading failures by stopping requests to failing services.

**Configuration**:
- Failure threshold: 5 consecutive failures
- Recovery timeout: 300 seconds
- Auto-recovery: Attempts reset after timeout

**Status Transitions**:
```
CLOSED (normal) → OPEN (failing) → HALF_OPEN (recovering) → CLOSED
```

**Usage**:

```python
from services.telegram import telegram_service

# Automatically handled by TelegramService
message = await telegram_service.send_message(
    chat_id=123,
    text="Medication reminder"
)

# If circuit is open, returns None
if message is None:
    # Handle service unavailable
    logger.error("Telegram service unavailable")
```

### 2. Retry with Exponential Backoff

Automatically retries failed operations with increasing delays.

**Configuration**:
- Max attempts: 3
- Initial delay: 2 seconds
- Max delay: 10 seconds
- Multiplier: 1 (exponential base)

**Retry Delays**:
```
Attempt 1: Immediate
Attempt 2: 2-10 seconds
Attempt 3: 2-10 seconds
```

**Usage**:

```python
from resilience import with_retry, RetryConfig

config = RetryConfig(max_attempts=3, initial_delay=1, max_delay=60)

@with_retry(config)
async def send_notification(chat_id: int, text: str):
    return await telegram_service.send_message(chat_id, text)
```

### 3. Rate Limiter

Token bucket algorithm for rate limiting.

**Usage**:

```python
from resilience import RateLimiter

limiter = RateLimiter(rate=100, per_seconds=60)  # 100 req/min

if limiter.allow():
    # Process request
    pass
else:
    retry_after = limiter.get_retry_after()
    raise RateLimitException(retry_after)
```

### 4. Health Checks

Monitor service health with exponential backoff recovery.

**Usage**:

```python
from resilience import HealthCheck

health = HealthCheck("Telegram Service", check_interval=30)

async def check_telegram():
    return await telegram_service.test_connection()

result = await health.check(check_telegram)
if not health.is_healthy():
    # Take action on unhealthy service
    logger.warning("Service unhealthy")
```

### 5. Timeout Management

Enforce operation timeouts with context manager.

**Usage**:

```python
from resilience import Timeout

try:
    with Timeout(seconds=10, operation="Database Query") as timeout:
        result = db.query(Patient).first()
        timeout.check()  # Check if still within timeout
except TimeoutException:
    logger.error("Operation timed out")
```

### 6. Bulkhead Pattern

Limit concurrent operations to prevent resource exhaustion.

**Usage**:

```python
from resilience import BulkheadPattern

bulkhead = BulkheadPattern(max_concurrent=10)

with bulkhead:
    # Process request
    # Maximum 10 concurrent operations allowed
    handle_request()
```

## Database Resilience

### Health Monitoring

```python
from database_health import database_health

# Check connection
if database_health.check_connection():
    logger.info("Database healthy")
else:
    logger.error("Database unhealthy")

# Get status
status = database_health.get_status()
print(status)
# {
#   'healthy': True,
#   'last_check': datetime.utcnow(),
#   'consecutive_failures': 0
# }

# Automatic reconnection
database_health.reconnect()

# Wait for ready (on startup)
await database_health.wait_for_ready(timeout=60)
```

### Connection Pooling

SQLAlchemy connection pool configuration:
- Pool size: 10 connections
- Max overflow: 20 additional connections
- Pool recycle: 3600 seconds (prevents stale connections)
- Pre-ping: Verifies connections before use

**Effect**: Connections that become idle are recycled, and broken connections are detected.

## Failed Notification Recovery

### Dead Letter Queue

Failed notifications are stored in `failed_notifications` table for retry.

**Schema**:
```
id, medication_log_id, telegram_message_id, status, error_message, retry_count, last_retry_at
```

**Status Values**: `pending`, `failed`, `resolved`, `abandoned`

### Processing

```python
from failed_notifications_handler import FailedNotificationProcessor
from database import SessionLocal

db = SessionLocal()
processor = FailedNotificationProcessor(db)

# Manually trigger retry
results = await processor.process_failed_notifications(limit=100)
print(results)
# {'total': 10, 'resolved': 7, 'retried': 2, 'failed': 1}

# Get statistics
stats = processor.get_stats()
print(stats)
# {'failed': 2, 'resolved': 8, 'abandoned': 0, 'total': 10}

db.close()
```

### DLQ Endpoints

```
GET  /api/v1/notifications/failed             # List failed notifications
GET  /api/v1/notifications/failed/stats       # Get statistics
POST /api/v1/notifications/failed/retry       # Manually trigger retry
```

## Graceful Shutdown

Application performs graceful shutdown on signals (SIGTERM, SIGINT):

1. Stop accepting new requests
2. Wait for in-flight requests to complete
3. Close database connections
4. Stop background scheduler
5. Log shutdown complete

## Monitoring & Alerts

### Key Metrics

- `telegram_api_requests_failed` - Failed Telegram API calls
- `medication_scheduler_jobs_failed` - Failed scheduler runs
- `database_connection_failures` - Failed database connections
- `failed_notifications_count` - Notifications in DLQ

### Health Endpoints

```
GET /health/health  # Checks database connectivity
GET /health/ready   # Checks readiness for traffic
```

Response:
```json
{
  "status": "healthy",
  "service": "medication-reminder-api",
  "database": "connected"
}
```

## Best Practices

### 1. Error Handling

```python
# BAD - Generic exception
try:
    process()
except Exception as e:
    logger.error(f"Error: {e}")

# GOOD - Specific exception handling
try:
    process()
except DatabaseException as e:
    logger.error(f"Database error: {e.message}")
    # Maybe retry or use fallback
except TelegramException as e:
    logger.error(f"Telegram error: {e.message}")
    # Record for DLQ
except Exception as e:
    logger.exception(f"Unexpected error: {e}")
```

### 2. Retry Logic

```python
# BAD - No retry
result = await send_notification(chat_id, text)

# GOOD - With retry
from resilience import with_retry
@with_retry()
async def send_with_retry(chat_id, text):
    return await send_notification(chat_id, text)

result = await send_with_retry(chat_id, text)
```

### 3. Timeouts

```python
# BAD - No timeout
await long_operation()

# GOOD - With timeout
try:
    with Timeout(30, "Long operation"):
        await long_operation()
except TimeoutException:
    logger.error("Operation timed out")
```

### 4. Resource Limits

```python
# BAD - Unbounded concurrency
for item in items:
    await process_async(item)

# GOOD - Limited concurrency
bulkhead = BulkheadPattern(max_concurrent=10)
for item in items:
    with bulkhead:
        await process_async(item)
```

## Troubleshooting

### Circuit Breaker Open

**Symptom**: Service returns 503 "circuit breaker is open"

**Cause**: Service has failed 5+ times consecutively

**Resolution**:
1. Check logs for the underlying failures
2. Fix the root cause
3. Circuit automatically recovers after 300s
4. Or restart the application

### High Failed Notifications

**Symptom**: DLQ has many failed notifications

**Cause**: Telegram API failures, network issues

**Resolution**:
1. Check `GET /api/v1/notifications/failed/stats`
2. Verify Telegram bot token and webhook secret
3. Check network connectivity
4. Manually retry: `POST /api/v1/notifications/failed/retry`

### Database Connection Errors

**Symptom**: Database connection failures in logs

**Cause**: Database unavailable, connection pool exhausted

**Resolution**:
1. Verify database is running and accessible
2. Check connection string in `.env`
3. Review connection pool settings
4. Check for connection leaks in code

## References

- [Circuit Breaker Pattern](https://martinfowler.com/bliki/CircuitBreaker.html)
- [Retry Pattern with Exponential Backoff](https://en.wikipedia.org/wiki/Exponential_backoff)
- [Bulkhead Pattern](https://en.wikipedia.org/wiki/Bulkhead_(partition))
- [Dead Letter Queue](https://en.wikipedia.org/wiki/Dead_letter_queue)
