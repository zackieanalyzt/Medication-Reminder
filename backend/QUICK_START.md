# Quick Start Guide

## Prerequisites

- Python 3.9+ (or Docker)
- PostgreSQL 12+ (existing server on your network)
- Telegram Bot Token (from @BotFather)
- Network connectivity to PostgreSQL server

## Setup

### Option 1: Docker (Recommended)

```bash
# Copy environment file
cp ../.env.example .env

# Update .env with your PostgreSQL server details
# DATABASE_URL=postgresql://user:password@your-postgres-server:5432/medication_reminder
# TELEGRAM_BOT_TOKEN=your-token
# TELEGRAM_WEBHOOK_SECRET=your-secret

# Start application (without PostgreSQL container)
cd ..
docker-compose up -d api prometheus grafana

# Run migrations
docker-compose exec api alembic upgrade head

# Access: http://localhost:8000
```

### Option 2: Local Python Environment

```bash
# Install dependencies
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Configure database
cp .env.example .env
# Edit .env with your PostgreSQL connection string:
# DATABASE_URL=postgresql://user:password@your-postgres-server:5432/medication_reminder
```

### 3. Run Migrations

```bash
# Run all pending migrations
alembic upgrade head
```

This will:
- Create all tables with schema
- Insert reference data (dosage forms, units, methods, presets)
- Set up indexes for performance

### 4. Initialize Database (Optional)
```bash
python init_database.py
```

This will seed reference data if migrations didn't.

### 5. Start Development Server
```bash
uvicorn main:app --reload
```

Server runs at `http://localhost:8000`

## Testing API

### Health Check
```bash
curl http://localhost:8000/health/health
curl http://localhost:8000/health/ready
```

### Create Patient
```bash
curl -X POST http://localhost:8000/api/v1/patients \
  -H "Content-Type: application/json" \
  -d '{
    "full_name_th": "สมชาย โชคดี",
    "age": 65,
    "gender": "male"
  }'
```

### List Patients
```bash
curl "http://localhost:8000/api/v1/patients?search=สมชาย&limit=10"
```

### Get API Docs
Visit `http://localhost:8000/docs` (Swagger UI)
Visit `http://localhost:8000/redoc` (ReDoc)

## Telegram Bot Setup

### 1. Get Bot Token
- Message @BotFather on Telegram
- Use `/newbot` command
- Follow prompts to create bot
- Copy token and add to `.env`

### 2. Register Webhook (Production)
```bash
curl -X POST "https://api.telegram.org/bot<TOKEN>/setWebhook" \
  -d "url=https://yourdomain.com/api/v1/telegram/webhook"
```

### 3. Local Testing with ngrok
```bash
# In another terminal
ngrok http 8000

# Register ngrok URL
export TELEGRAM_WEBHOOK_URL=https://your-ngrok-url.ngrok.io/api/v1/telegram/webhook
curl -X POST http://localhost:8000/api/v1/telegram/setup-webhook
```

### 4. Test Bot Connection
```bash
curl http://localhost:8000/api/v1/telegram/status
```

### 5. Send Test Message
```bash
curl -X POST http://localhost:8000/api/v1/telegram/test-message \
  -H "Content-Type: application/json" \
  -d '{"chat_id":123456789,"text":"ทดสอบระบบแจ้งเตือนยา"}'
```

### 6. Link Patient in Telegram Chat
Open your bot in Telegram and send:
```text
/start
/link 123
```

## Project Structure
```
backend/
├── alembic/              # Database migrations
├── models/               # SQLAlchemy ORM models
├── routers/              # API endpoints
├── schemas/              # Pydantic request/response schemas
├── services/             # Business logic (Telegram, Scheduler)
├── utils/                # Utilities (adherence calculation)
├── main.py              # FastAPI app
├── config.py            # Configuration with validation
├── database.py          # SQLAlchemy setup
├── logging_config.py    # Structured logging
├── middleware.py        # Request middleware
├── init_database.py     # Database seeding
├── background_scheduler.py  # APScheduler setup
└── requirements.txt     # Python dependencies
```

## Environment Variables

See `.env.example` for all available options:
- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: JWT signing key
- `TELEGRAM_BOT_TOKEN`: Telegram bot token
- `TELEGRAM_WEBHOOK_SECRET`: Webhook HMAC secret
- `LOG_LEVEL`: Logging verbosity (INFO, DEBUG, etc.)

## Common Commands

```bash
# Run migrations
alembic upgrade head

# Create new migration
alembic revision --autogenerate -m "Description"

# Rollback one migration
alembic downgrade -1

# View migration history
alembic history

# Start with auto-reload
uvicorn main:app --reload

# Start on specific port
uvicorn main:app --host 0.0.0.0 --port 9000
```

## Monitoring

### Health Endpoints
- `GET /health/health` - Application health
- `GET /health/ready` - Readiness for traffic

### Metrics (Phase 8)
- Prometheus metrics endpoint (coming in Phase 8)
- Structured JSON logging with correlation IDs
- Scheduler heartbeat monitoring

## Next Steps

1. **Phase 6**: Run comprehensive test suite
2. **Phase 7**: Error handling and resilience improvements
3. **Phase 8**: Observability and monitoring
4. **Phase 9**: Docker and CI/CD setup

## Troubleshooting

### Database Connection Error
- Verify PostgreSQL is running
- Check DATABASE_URL in .env
- Ensure database exists and user has permissions

### Telegram Webhook Issues
- Verify TELEGRAM_BOT_TOKEN in .env
- Check webhook signature validation
- Monitor logs for HMAC errors

### Migration Failures
- Drop schema and recreate: `alembic downgrade -1`
- Or reset to initial: `alembic downgrade 001`

## Support

See documentation:
- `API_ENDPOINTS.md` - Complete API reference
- `TELEGRAM_SETUP.md` - Telegram integration guide
- `backend/README.md` - Backend setup details
