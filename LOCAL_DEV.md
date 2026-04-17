# Local Development Guide (Terminal Testing)

Run the application directly without Docker containers.

## Prerequisites

- Python 3.11+
- PostgreSQL 12+ (running on your network)
- pip (Python package manager)
- curl or httpie (for API testing)

## 1. Setup Virtual Environment

```bash
cd Medication-Reminder/backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

## 2. Install Dependencies

```bash
# Install production dependencies
pip install -r requirements.txt

# Install development/testing dependencies
pip install -r requirements-dev.txt
```

## 3. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your PostgreSQL server details
# Open .env in your editor and update:
# DATABASE_URL=postgresql://user:password@your-postgres-server:5432/medication_reminder
# TELEGRAM_BOT_TOKEN=your-telegram-token
# TELEGRAM_WEBHOOK_SECRET=your-webhook-secret
```

Example `.DATABASE_URL`:
```
DATABASE_URL=postgresql://postgres:password@192.168.1.100:5432/medication_reminder
```

## 4. Initialize Database

```bash
# Run migrations to create tables
alembic upgrade head

# Verify connection
python3 -c "from database import SessionLocal; db = SessionLocal(); print('Database connected!')"
```

## 5. Run Application

```bash
# Start the application (with auto-reload)
uvicorn main:app --reload

# Output should show:
# INFO:     Uvicorn running on http://127.0.0.1:8000
# Press CTRL+C to quit
```

Application available at:
- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 6. Test API (in new terminal)

Keep the app running in one terminal, use another for testing.

### Health Checks

```bash
# Health check (database connectivity)
curl http://localhost:8000/health/health

# Readiness check (ready for traffic)
curl http://localhost:8000/health/ready

# Response:
# {"status":"healthy","service":"medication-reminder-api","database":"connected"}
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

# Response:
# {"id":1,"full_name_th":"สมชาย โชคดี","age":65,"gender":"male",...}
```

### List Patients

```bash
curl http://localhost:8000/api/v1/patients

# Response:
# {"data":[...],"total":1,"skip":0,"limit":50}
```

### Search Patients

```bash
curl "http://localhost:8000/api/v1/patients?search=สมชาย&limit=10"
```

### Get Patient

```bash
curl http://localhost:8000/api/v1/patients/1
```

### Update Patient

```bash
curl -X PUT http://localhost:8000/api/v1/patients/1 \
  -H "Content-Type: application/json" \
  -d '{"age": 66}'
```

### Delete Patient (soft delete)

```bash
curl -X DELETE http://localhost:8000/api/v1/patients/1
```

### Create Medication

```bash
curl -X POST http://localhost:8000/api/v1/medications \
  -H "Content-Type: application/json" \
  -d '{
    "name_th": "พาราเซตามอล",
    "dosage_form": "ยาเม็ด",
    "strength": "500mg",
    "route": "oral"
  }'
```

### Get Reference Data

```bash
# Dosage forms
curl http://localhost:8000/api/v1/reference/dosage-forms

# Units
curl http://localhost:8000/api/v1/reference/units

# Administration methods
curl http://localhost:8000/api/v1/reference/administration-methods

# Frequency presets
curl http://localhost:8000/api/v1/reference/frequency-presets
```

## 7. Run Tests

```bash
# Run all tests with coverage
pytest --cov=. --cov-report=html

# View coverage report
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
start htmlcov/index.html  # Windows

# Run specific test file
pytest tests/test_patients.py

# Run with verbose output
pytest -v

# Run with print output
pytest -s

# Run single test
pytest tests/test_patients.py::TestPatientEndpoints::test_create_patient
```

## 8. Useful Testing Tools

### httpie (more readable than curl)

```bash
# Install
pip install httpie

# Create patient
http POST http://localhost:8000/api/v1/patients \
  full_name_th="สมชาย" age:=65 gender="male"

# List patients
http http://localhost:8000/api/v1/patients

# Get patient
http http://localhost:8000/api/v1/patients/1

# Update patient
http PUT http://localhost:8000/api/v1/patients/1 age:=66

# Delete patient
http DELETE http://localhost:8000/api/v1/patients/1
```

### Python Interactive Shell

```bash
# Start Python shell in project context
python3

# In Python shell:
from database import SessionLocal
from models import Patient

db = SessionLocal()

# Create patient
patient = Patient(full_name_th="ทดสอบ", age=60, gender="male")
db.add(patient)
db.commit()
print(f"Created patient {patient.id}")

# Query patients
patients = db.query(Patient).all()
for p in patients:
    print(f"{p.id}: {p.full_name_th}")

# Close
db.close()
```

## 9. Code Quality Checks

```bash
# Format code with black
black .

# Check linting with ruff
ruff check .

# Type checking with mypy
mypy . --ignore-missing-imports

# All checks
black . && ruff check . && mypy . --ignore-missing-imports && pytest
```

## 10. Database Operations

### Direct PostgreSQL Access

```bash
# Connect to your PostgreSQL server
psql -h your-postgres-server -U your-user -d medication_reminder

# In psql:
# List tables
\dt medication_reminder.*

# View patients
SELECT * FROM medication_reminder.patients;

# View medications
SELECT * FROM medication_reminder.medications;

# Run SQL
SELECT count(*) FROM medication_reminder.medication_logs;

# Exit
\q
```

### Database Backups

```bash
# Backup database
pg_dump -h your-postgres-server -U your-user -d medication_reminder > backup.sql

# Restore from backup
psql -h your-postgres-server -U your-user -d medication_reminder < backup.sql
```

## 11. Debugging

### View Application Logs

```bash
# Logs are printed to console when running with uvicorn
# Enable DEBUG logging by updating .env:
LOG_LEVEL=DEBUG

# Then restart the application
```

### Database Logs

```bash
# View database logs (if enabled)
tail -f /var/log/postgresql/postgresql.log
```

### Python Debugging

```bash
# Add to code where you want to debug
import pdb; pdb.set_trace()

# Or use breakpoint() (Python 3.7+)
breakpoint()

# Run with: python3 -m pdb main.py
```

## 12. Development Workflow

```bash
# 1. Activate venv
source venv/bin/activate

# 2. Start application
uvicorn main:app --reload

# 3. In another terminal, run tests
pytest -s

# 4. Test API endpoints
curl http://localhost:8000/api/v1/patients

# 5. Check code quality
ruff check .
mypy . --ignore-missing-imports

# 6. Format if needed
black .

# 7. Make changes
# Edit code...

# 8. Application auto-reloads, re-run tests
pytest -s
```

## 13. Troubleshooting

### PostgreSQL Connection Error

```bash
# Test connection
python3 -c "from database import engine; engine.execute('SELECT 1')"

# If fails, check:
# 1. PostgreSQL is running
# 2. DATABASE_URL is correct
# 3. Network connectivity
# 4. Firewall allows port 5432
```

### Module Import Error

```bash
# Verify virtual environment is activated
which python3  # Should show venv path

# Reinstall dependencies
pip install -r requirements.txt

# Clear Python cache
find . -type d -name __pycache__ -exec rm -r {} +
find . -type f -name "*.pyc" -delete
```

### Alembic Migration Error

```bash
# Check migration status
alembic history

# Downgrade one migration
alembic downgrade -1

# Re-run migrations
alembic upgrade head
```

### Port Already in Use

```bash
# Use different port
uvicorn main:app --reload --port 8001

# Or kill existing process
lsof -i :8000
kill -9 <PID>
```

## 14. Testing Scenarios

### Test Patient CRUD

```bash
#!/bin/bash
BASE_URL="http://localhost:8000/api/v1"

# Create
echo "Creating patient..."
RESPONSE=$(curl -s -X POST $BASE_URL/patients \
  -H "Content-Type: application/json" \
  -d '{"full_name_th":"ทดสอบ","age":60,"gender":"male"}')
PATIENT_ID=$(echo $RESPONSE | grep -o '"id":[0-9]*' | cut -d: -f2)
echo "Created patient $PATIENT_ID"

# Read
echo "Reading patient..."
curl -s $BASE_URL/patients/$PATIENT_ID | jq .

# Update
echo "Updating patient..."
curl -s -X PUT $BASE_URL/patients/$PATIENT_ID \
  -H "Content-Type: application/json" \
  -d '{"age":61}' | jq .

# Delete
echo "Deleting patient..."
curl -s -X DELETE $BASE_URL/patients/$PATIENT_ID
echo "Deleted"
```

Save as `test_crud.sh` and run:
```bash
chmod +x test_crud.sh
./test_crud.sh
```

## 15. Performance Testing

```bash
# Install Apache Bench
apt-get install apache2-utils  # Linux
brew install httpd             # macOS

# Load test (100 requests, 10 concurrent)
ab -n 100 -c 10 http://localhost:8000/api/v1/patients

# Or use Apache Locust
pip install locust
# Create locustfile.py and run:
locust -f locustfile.py --host=http://localhost:8000
```

## Environment Variables Reference

```env
# Database
DATABASE_URL=postgresql://user:password@host:5432/database

# Application
APP_NAME=Medication Reminder
APP_ENV=development
DEBUG=true
LOG_LEVEL=DEBUG

# Security
SECRET_KEY=dev-key-only
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000

# Rate Limiting
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_PERIOD_SECONDS=60

# Telegram
TELEGRAM_BOT_TOKEN=your-token
TELEGRAM_WEBHOOK_SECRET=your-secret

# Database Pool
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
DB_POOL_RECYCLE=3600
```

## Next Steps

1. ✅ Setup venv and install dependencies
2. ✅ Configure .env with your PostgreSQL server
3. ✅ Run migrations with alembic
4. ✅ Start application with uvicorn
5. ✅ Test API with curl or httpie
6. ✅ Run test suite with pytest
7. ✅ Make code changes and iterate
8. ✅ Check code quality with black/ruff/mypy

Enjoy development! 🚀
