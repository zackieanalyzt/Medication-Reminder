from sqlalchemy import Column, String, DateTime, Integer
from models.base import Base, TimestampMixin, BIGINT_PRIMARY_KEY, table_args_with_schema


class FailedNotification(Base, TimestampMixin):
    __tablename__ = "failed_notifications"
    __table_args__ = table_args_with_schema()

    id = Column(BIGINT_PRIMARY_KEY, primary_key=True)
    medication_log_id = Column(BIGINT_PRIMARY_KEY, nullable=False)
    course_item_id = Column(BIGINT_PRIMARY_KEY, nullable=False)
    telegram_message_id = Column(BIGINT_PRIMARY_KEY, nullable=True)
    status = Column(String, nullable=False)
    error_message = Column(String, nullable=True)
    retry_count = Column(Integer, default=0)
    last_retry_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<FailedNotification(id={self.id}, medication_log_id={self.medication_log_id})>"


class SchedulerHeartbeat(Base, TimestampMixin):
    __tablename__ = "scheduler_heartbeat"
    __table_args__ = table_args_with_schema()

    id = Column(BIGINT_PRIMARY_KEY, primary_key=True)
    scheduler_name = Column(String, nullable=False, unique=True)
    last_run = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<SchedulerHeartbeat(scheduler_name={self.scheduler_name})>"
