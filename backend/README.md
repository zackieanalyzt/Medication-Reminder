# Medication Reminder Backend

FastAPI-based backend for the Medication Reminder Application.

## Project Structure

```
backend/
├── alembic/               # Database migrations
├── routers/              # API endpoint routers
├── config.py             # Environment configuration with Pydantic validation
├── database.py           # SQLAlchemy engine and session setup
├── logging_config.py     # Structured JSON logging with correlation IDs
├── middleware.py         # CORS, correlation ID, and logging middleware
├── main.py              # FastAPI app initialization
└── requirements.txt     # Python dependencies
```

## Setup

### 1. Create Virtual Environment
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment
```bash
cp .env.example .env
# Edit .env with your database URL and credentials
```

### 4. Run Database Migrations
```bash
alembic upgrade head
```

### 5. Start Development Server
```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`
- API docs: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- Health check: `http://localhost:8000/health/health`
- Readiness check: `http://localhost:8000/health/ready`

## Environment Variables

See `.env.example` for all available configuration options:
- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: JWT signing key (change in production)
- `TELEGRAM_BOT_TOKEN`: Telegram bot token for notifications
- `ALLOWED_ORIGINS`: CORS allowed origins

## Logging

All logs are output as JSON with structured fields:
- `timestamp`: ISO 8601 timestamp
- `level`: Log level (INFO, ERROR, etc.)
- `message`: Log message
- `correlation_id`: Request correlation ID for tracing

## Database Migrations

Create a new migration:
```bash
alembic revision --autogenerate -m "Description"
```

Apply migrations:
```bash
alembic upgrade head
```

## Next Phases

- Phase 2: JWT Authentication & Security
- Phase 3: Database Models & SQLAlchemy Setup
- Phase 4: API Endpoints
- Phase 5: Telegram Integration & Scheduler
- Phase 6: Testing Suite
- Phase 7: Error Handling & Resilience
- Phase 8: Observability & Monitoring
- Phase 9: DevOps & Deployment
