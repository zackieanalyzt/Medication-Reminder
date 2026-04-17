import logging
from prometheus_client import Counter, Histogram, Gauge, CollectorRegistry
from datetime import datetime

logger = logging.getLogger(__name__)

# Create registry
registry = CollectorRegistry()

# Application metrics
app_requests_total = Counter(
    "app_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
    registry=registry,
)

app_request_duration_seconds = Histogram(
    "app_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "endpoint"],
    registry=registry,
    buckets=(0.1, 0.5, 1.0, 2.5, 5.0),
)

app_exceptions_total = Counter(
    "app_exceptions_total",
    "Total exceptions raised",
    ["exception_type"],
    registry=registry,
)

# Medication/Adherence metrics
medication_notifications_total = Counter(
    "medication_notifications_total",
    "Total medication reminder notifications sent",
    ["status"],  # sent, failed, skipped
    registry=registry,
)

medication_notifications_latency_seconds = Histogram(
    "medication_notifications_latency_seconds",
    "Time from scheduled to notification sent (seconds)",
    registry=registry,
    buckets=(60, 300, 600, 1800, 3600),
)

medication_logs_total = Counter(
    "medication_logs_total",
    "Total medication logs created",
    ["status"],  # taken, skipped, missed
    registry=registry,
)

medication_adherence_rate = Gauge(
    "medication_adherence_rate",
    "Current medication adherence rate (%)",
    ["patient_id"],
    registry=registry,
)

# Scheduler metrics
medication_scheduler_jobs_total = Counter(
    "medication_scheduler_jobs_total",
    "Total scheduler job executions",
    ["job_name", "status"],  # success, failure
    registry=registry,
)

medication_scheduler_jobs_seconds = Histogram(
    "medication_scheduler_jobs_seconds",
    "Scheduler job execution duration (seconds)",
    ["job_name"],
    registry=registry,
    buckets=(1, 5, 10, 30, 60),
)

medication_scheduler_pending_count = Gauge(
    "medication_scheduler_pending_count",
    "Number of pending medication reminders",
    registry=registry,
)

scheduler_heartbeat_timestamp = Gauge(
    "scheduler_heartbeat_timestamp",
    "Scheduler last run timestamp",
    registry=registry,
)

# Telegram metrics
telegram_api_requests_total = Counter(
    "telegram_api_requests_total",
    "Total Telegram API requests",
    ["endpoint", "status"],  # success, failure, timeout
    registry=registry,
)

telegram_api_request_duration_seconds = Histogram(
    "telegram_api_request_duration_seconds",
    "Telegram API request duration (seconds)",
    ["endpoint"],
    registry=registry,
    buckets=(0.1, 0.5, 1.0, 2.5, 5.0, 10.0),
)

telegram_circuit_breaker_state = Gauge(
    "telegram_circuit_breaker_state",
    "Telegram circuit breaker state (0=closed, 1=open)",
    registry=registry,
)

telegram_circuit_breaker_failures = Gauge(
    "telegram_circuit_breaker_failures",
    "Telegram circuit breaker consecutive failures",
    registry=registry,
)

# Database metrics
database_connection_pool_size = Gauge(
    "database_connection_pool_size",
    "Database connection pool current size",
    registry=registry,
)

database_connection_pool_overflow = Gauge(
    "database_connection_pool_overflow",
    "Database connection pool overflow count",
    registry=registry,
)

database_query_duration_seconds = Histogram(
    "database_query_duration_seconds",
    "Database query execution duration (seconds)",
    ["query_type"],
    registry=registry,
    buckets=(0.01, 0.05, 0.1, 0.5, 1.0),
)

database_queries_total = Counter(
    "database_queries_total",
    "Total database queries",
    ["query_type", "status"],  # success, failure
    registry=registry,
)

# Failed notification metrics
failed_notifications_dlq_size = Gauge(
    "failed_notifications_dlq_size",
    "Number of notifications in dead letter queue",
    registry=registry,
)

failed_notifications_retries_total = Counter(
    "failed_notifications_retries_total",
    "Total retry attempts on failed notifications",
    ["result"],  # resolved, still_failed
    registry=registry,
)

# Cache metrics (for future use)
cache_hits_total = Counter(
    "cache_hits_total",
    "Total cache hits",
    ["cache_name"],
    registry=registry,
)

cache_misses_total = Counter(
    "cache_misses_total",
    "Total cache misses",
    ["cache_name"],
    registry=registry,
)


class MetricsRecorder:
    """Helper class to record metrics."""

    @staticmethod
    def record_request(method: str, endpoint: str, status: int, duration: float):
        """Record HTTP request metrics."""
        app_requests_total.labels(method=method, endpoint=endpoint, status=status).inc()
        app_request_duration_seconds.labels(method=method, endpoint=endpoint).observe(duration)

    @staticmethod
    def record_exception(exception_type: str):
        """Record exception metrics."""
        app_exceptions_total.labels(exception_type=exception_type).inc()

    @staticmethod
    def record_notification_sent(status: str):
        """Record medication notification sent."""
        medication_notifications_total.labels(status=status).inc()

    @staticmethod
    def record_notification_latency(latency_seconds: float):
        """Record notification latency."""
        medication_notifications_latency_seconds.observe(latency_seconds)

    @staticmethod
    def record_medication_log(status: str):
        """Record medication log created."""
        medication_logs_total.labels(status=status).inc()

    @staticmethod
    def set_adherence_rate(patient_id: int, rate: float):
        """Set patient adherence rate."""
        medication_adherence_rate.labels(patient_id=patient_id).set(rate)

    @staticmethod
    def record_scheduler_job(job_name: str, status: str, duration: float):
        """Record scheduler job execution."""
        medication_scheduler_jobs_total.labels(job_name=job_name, status=status).inc()
        medication_scheduler_jobs_seconds.labels(job_name=job_name).observe(duration)

    @staticmethod
    def set_pending_medications(count: int):
        """Set pending medication count."""
        medication_scheduler_pending_count.set(count)

    @staticmethod
    def update_scheduler_heartbeat():
        """Update scheduler heartbeat timestamp."""
        scheduler_heartbeat_timestamp.set(datetime.utcnow().timestamp())

    @staticmethod
    def record_telegram_request(endpoint: str, status: str, duration: float):
        """Record Telegram API request."""
        telegram_api_requests_total.labels(endpoint=endpoint, status=status).inc()
        telegram_api_request_duration_seconds.labels(endpoint=endpoint).observe(duration)

    @staticmethod
    def set_circuit_breaker_state(is_open: bool, failure_count: int):
        """Set circuit breaker state."""
        telegram_circuit_breaker_state.set(1 if is_open else 0)
        telegram_circuit_breaker_failures.set(failure_count)

    @staticmethod
    def record_database_query(query_type: str, status: str, duration: float):
        """Record database query."""
        database_queries_total.labels(query_type=query_type, status=status).inc()
        database_query_duration_seconds.labels(query_type=query_type).observe(duration)

    @staticmethod
    def set_dlq_size(size: int):
        """Set DLQ size."""
        failed_notifications_dlq_size.set(size)

    @staticmethod
    def record_retry_result(result: str):
        """Record retry result."""
        failed_notifications_retries_total.labels(result=result).inc()

    @staticmethod
    def record_cache_hit(cache_name: str):
        """Record cache hit."""
        cache_hits_total.labels(cache_name=cache_name).inc()

    @staticmethod
    def record_cache_miss(cache_name: str):
        """Record cache miss."""
        cache_misses_total.labels(cache_name=cache_name).inc()
