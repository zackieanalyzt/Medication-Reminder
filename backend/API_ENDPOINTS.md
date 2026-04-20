# Medication Reminder API Endpoints

All endpoints use `/api/v1` prefix and return JSON responses.

## Health Check

- `GET /health/health` - Application health status
- `GET /health/ready` - Application readiness status

## Patients

- `GET /api/v1/patients` - List patients (pagination, search, sort)
  - Query params: `search`, `skip` (default: 0), `limit` (default: 50), `sort` (default: -created_at)
- `POST /api/v1/patients` - Create patient
- `GET /api/v1/patients/{patient_id}` - Get patient details
- `PUT /api/v1/patients/{patient_id}` - Update patient
- `DELETE /api/v1/patients/{patient_id}` - Soft delete patient

## Medications

- `GET /api/v1/medications` - List medications (pagination, search, sort)
  - Query params: `search`, `skip` (default: 0), `limit` (default: 50), `sort` (default: -created_at)
- `POST /api/v1/medications` - Create medication
- `GET /api/v1/medications/{medication_id}` - Get medication details
- `PUT /api/v1/medications/{medication_id}` - Update medication
- `DELETE /api/v1/medications/{medication_id}` - Soft delete medication

## Medication Courses

- `GET /api/v1/patients/{patient_id}/courses` - List courses for a patient
  - Query params: `skip` (default: 0), `limit` (default: 50), `sort` (default: -created_at)
- `POST /api/v1/patients/{patient_id}/courses` - Create course for patient
- `GET /api/v1/courses/{course_id}` - Get course details
- `PUT /api/v1/courses/{course_id}` - Update course
- `DELETE /api/v1/courses/{course_id}` - Soft delete course

## Course Items (Medications in a Course)

- `POST /api/v1/courses/{course_id}/items` - Add medication to course
- `GET /api/v1/course-items/{item_id}` - Get course item details
- `PUT /api/v1/course-items/{item_id}` - Update course item
- `DELETE /api/v1/course-items/{item_id}` - Soft delete course item

## Medication Logs

- `GET /api/v1/course-items/{item_id}/logs` - List logs for a medication
  - Query params: `status` (filter by taken/skipped/missed), `skip`, `limit`, `sort`
- `POST /api/v1/course-items/{item_id}/logs` - Create medication log
- `GET /api/v1/logs/{log_id}` - Get log details
- `PUT /api/v1/logs/{log_id}` - Update log
- `DELETE /api/v1/logs/{log_id}` - Delete log

## Reference Data

- `GET /api/v1/reference/dosage-forms` - Get all dosage forms
- `GET /api/v1/reference/units` - Get all units
- `GET /api/v1/reference/administration-methods` - Get all administration methods
- `GET /api/v1/reference/frequency-presets` - Get all frequency presets

## Telegram

- `GET /api/v1/telegram/status` - Check bot token and fetch bot metadata
- `POST /api/v1/telegram/setup-webhook` - Register webhook using configured URL or provided body
- `POST /api/v1/telegram/test-message` - Send a test message to a specific `chat_id`
- `POST /api/v1/telegram/register` - Register Telegram chat manually
- `GET /api/v1/telegram/users/{patient_id}` - List Telegram chats linked to a patient
- `POST /api/v1/telegram/webhook` - Telegram webhook receiver

## Features

- ✅ API Versioning (`/api/v1/`)
- ✅ Pagination (default 50, max 200 items)
- ✅ Search filtering (name-based)
- ✅ Sorting (prefix with `-` for descending)
- ✅ Soft delete support (deleted_at field)
- ✅ Audit tracking (created_by, updated_by)
- ✅ OpenAPI/Swagger docs at `/docs`

## Example Requests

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

### List Patients with Search
```bash
curl "http://localhost:8000/api/v1/patients?search=สมชาย&limit=10&sort=-created_at"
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
