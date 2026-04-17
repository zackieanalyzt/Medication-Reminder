import logging
from datetime import datetime, timedelta
from sqlalchemy.exc import SQLAlchemyError, OperationalError
from sqlalchemy.orm import Session
from sqlalchemy import text
from database import SessionLocal, engine

logger = logging.getLogger(__name__)


class DatabaseHealthCheck:
    """Monitor and manage database health."""

    def __init__(self, check_interval: int = 30, max_retries: int = 3):
        self.check_interval = check_interval
        self.max_retries = max_retries
        self.last_check = None
        self.is_healthy = True
        self.consecutive_failures = 0

    def check_connection(self) -> bool:
        """Test database connection."""
        try:
            with SessionLocal() as db:
                db.execute(text("SELECT 1"))
            self.is_healthy = True
            self.consecutive_failures = 0
            self.last_check = datetime.utcnow()
            logger.info("Database connection healthy")
            return True
        except (SQLAlchemyError, OperationalError) as e:
            logger.error(f"Database connection failed: {str(e)}")
            self.consecutive_failures += 1
            self.last_check = datetime.utcnow()

            if self.consecutive_failures >= self.max_retries:
                self.is_healthy = False
                logger.warning("Database marked as unhealthy after retries")

            return False

    def get_status(self) -> dict:
        """Get database health status."""
        return {
            "healthy": self.is_healthy,
            "last_check": self.last_check,
            "consecutive_failures": self.consecutive_failures,
            "max_retries": self.max_retries,
        }

    def reconnect(self) -> bool:
        """Attempt to reconnect to database."""
        logger.info("Attempting database reconnection...")
        for attempt in range(1, self.max_retries + 1):
            logger.info(f"Reconnection attempt {attempt}/{self.max_retries}")
            if self.check_connection():
                logger.info("Database reconnection successful")
                return True
            if attempt < self.max_retries:
                import time
                time.sleep(2 ** attempt)  # Exponential backoff

        logger.error("Database reconnection failed")
        return False

    def wait_for_ready(self, timeout: int = 60) -> bool:
        """Wait for database to be ready."""
        import time
        start_time = time.time()

        while time.time() - start_time < timeout:
            if self.check_connection():
                return True
            time.sleep(1)

        logger.error(f"Database not ready after {timeout}s")
        return False


database_health = DatabaseHealthCheck()


async def init_db_connection():
    """Initialize database connection on startup."""
    logger.info("Initializing database connection...")
    if not database_health.wait_for_ready():
        raise Exception("Failed to connect to database on startup")
    logger.info("Database connection initialized")


async def shutdown_db_connection():
    """Clean up database connection on shutdown."""
    logger.info("Closing database connection...")
    engine.dispose()
    logger.info("Database connection closed")
