import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import settings
from logging_config import setup_logging
from middleware import CorrelationIdMiddleware, LoggingMiddleware
from database import engine, Base
from routers import health, patients, medications, patient_medications, logs, reference, telegram, adherence, failed_notifications, metrics, courses
from background_scheduler import start_scheduler, stop_scheduler
from database_health import init_db_connection, shutdown_db_connection
from error_handlers import register_error_handlers
from middleware_metrics import MetricsMiddleware
import models

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.app_name}")
    Base.metadata.create_all(bind=engine)
    await init_db_connection()
    start_scheduler()
    yield
    logger.info(f"Shutting down {settings.app_name}")
    stop_scheduler()
    await shutdown_db_connection()


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.add_middleware(MetricsMiddleware)
app.add_middleware(LoggingMiddleware)
app.add_middleware(CorrelationIdMiddleware)

setup_logging()

app.include_router(health.router)
app.include_router(patients.router)
app.include_router(medications.router)
app.include_router(courses.router)
app.include_router(patient_medications.router)
app.include_router(logs.router)
app.include_router(reference.router)
app.include_router(telegram.router)
app.include_router(adherence.router)
app.include_router(failed_notifications.router)
app.include_router(metrics.router)

register_error_handlers(app)


@app.on_event("startup")
async def startup_event():
    logger.info("Application startup complete")


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Application shutdown")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
