from datetime import datetime
from sqlalchemy import BigInteger, Column, DateTime, Integer, String
from sqlalchemy.orm import declarative_base
from config import settings

Base = declarative_base()

DATABASE_SCHEMA = None if settings.database_url.startswith("sqlite") else "medication_reminder"
BIGINT_PRIMARY_KEY = BigInteger().with_variant(Integer, "sqlite")


def table_args_with_schema():
    if DATABASE_SCHEMA:
        return {"schema": DATABASE_SCHEMA}
    return {}


def qualified_table_name(name: str) -> str:
    if DATABASE_SCHEMA:
        return f"{DATABASE_SCHEMA}.{name}"
    return name


class TimestampMixin:
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class AuditMixin(TimestampMixin):
    created_by = Column(String(100), nullable=True)
    updated_by = Column(String(100), nullable=True)
    deleted_at = Column(DateTime, nullable=True)

    @property
    def is_deleted(self):
        return self.deleted_at is not None
