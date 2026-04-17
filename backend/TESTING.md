# Testing Guide

## Setup

### Install Test Dependencies
```bash
pip install -r requirements-dev.txt
```

## Running Tests

### Run All Tests
```bash
pytest
```

### Run Specific Test File
```bash
pytest tests/test_patients.py
```

### Run Specific Test Class
```bash
pytest tests/test_patients.py::TestPatientEndpoints
```

### Run Specific Test
```bash
pytest tests/test_patients.py::TestPatientEndpoints::test_create_patient
```

## Coverage

### Generate Coverage Report
```bash
pytest --cov=. --cov-report=html
```

Opens `htmlcov/index.html` in browser for detailed report.

### View Terminal Coverage
```bash
pytest --cov=. --cov-report=term-missing
```

Shows which lines are not covered.

### Generate XML Report
```bash
pytest --cov=. --cov-report=xml
```

For CI/CD integration (e.g., CodeCov).

## Test Categories

### Unit Tests
- Adherence calculation logic
- Telegram security (HMAC validation)
- Circuit breaker pattern
- Utility functions

**Run**: `pytest tests/test_adherence.py tests/test_telegram_security.py`

### Integration Tests
- Database transactions
- Full request/response cycles
- Data persistence

**Run**: `pytest -k integration`

### API Tests
- All endpoints with TestClient
- Request validation
- Response schemas
- Error handling

**Run**: `pytest tests/test_*.py` (all except unit tests)

### Security Tests
- Webhook signature validation
- SQL injection prevention (via Pydantic)
- Invalid request handling

**Run**: `pytest tests/test_telegram_security.py`

### Functional Tests
- Patient CRUD
- Medication CRUD
- Course management
- Log tracking
- Adherence reports

**Run**: `pytest tests/test_patients.py tests/test_medications.py tests/test_courses.py tests/test_logs.py`

## Test Fixtures

All fixtures defined in `conftest.py`:

- `db_engine` - SQLite in-memory database
- `db_session` - Test database session with rollback
- `client` - FastAPI TestClient
- `sample_patient` - Test patient
- `sample_medication` - Test medication
- `sample_course` - Test course
- `sample_course_item` - Test course item
- `sample_dose_schedule` - Test schedule
- `sample_medication_log` - Test log

## Test Organization

```
tests/
├── conftest.py              # Fixtures and configuration
├── test_patients.py         # Patient endpoints
├── test_medications.py      # Medication endpoints
├── test_courses.py          # Course endpoints
├── test_logs.py             # Medication log endpoints
├── test_adherence.py        # Adherence calculation
├── test_telegram_security.py # Telegram/Security
├── test_reference_data.py   # Reference data endpoints
├── test_health_checks.py    # Health check endpoints
└── test_pagination.py       # Pagination and sorting
```

## Coverage Target

**Goal: >80% coverage**

Current focus areas:
- ✅ API endpoints (CRUD operations)
- ✅ Data validation
- ✅ Security (HMAC, circuit breaker)
- ✅ Adherence calculation
- ✅ Health checks
- ✅ Pagination and filtering

## Continuous Integration

Tests run automatically on:
- Pull requests
- Commits to main
- Scheduled daily runs

### GitHub Actions
See `.github/workflows/test.yml` for CI configuration.

## Code Quality

### Format Code
```bash
black .
```

### Check Linting
```bash
ruff check .
```

### Type Checking
```bash
mypy . --ignore-missing-imports
```

## Performance Testing

### Load Testing with Locust
```bash
locust -f tests/loadtest.py --host=http://localhost:8000
```

Tests:
- 10,000 medication schedules
- Concurrent reminder notifications
- Database query performance

## Debugging Tests

### Run with Print Output
```bash
pytest -s
```

### Run with Full Tracebacks
```bash
pytest -vv
```

### Run with PDB Debugger
```bash
pytest --pdb
```

Drops into debugger on test failure.

### Run Specific Test with Debug
```bash
pytest -s -vv tests/test_patients.py::TestPatientEndpoints::test_create_patient
```

## Best Practices

1. **Use fixtures** - Share setup code, keep tests DRY
2. **One assertion per test** - When possible, for clarity
3. **Test behavior, not implementation** - What does it do, not how
4. **Use meaningful names** - `test_create_patient_succeeds` not `test_1`
5. **Keep tests fast** - Use in-memory SQLite, avoid sleep()
6. **Test edge cases** - None values, empty lists, boundary conditions
7. **Mock external APIs** - Use responses library for HTTP calls
8. **Clean up** - Fixtures handle transaction rollback

## Troubleshooting

### Test Database Issues
- Tests use SQLite in-memory
- Each test transaction rolls back
- If issues persist: `pytest --cache-clear`

### Import Errors
- Ensure `tests/` has `__init__.py`
- Check Python path: `echo $PYTHONPATH`
- Install editable package: `pip install -e .`

### Fixture Not Found
- Verify fixture defined in `conftest.py`
- Check fixture scope (session, module, function)
- Ensure parameter names match fixture names

## Targets

| Metric | Target |
|--------|--------|
| Coverage | >80% |
| Pass Rate | 100% |
| Avg Test Time | <100ms |
| Total Suite Time | <30s |
