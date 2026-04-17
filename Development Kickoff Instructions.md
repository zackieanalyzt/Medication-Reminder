# 📋 สรุปสิ่งที่ต้องแก้ไขปรับปรุง
## Medication Reminder Application

**วันที่:** 17 April 2026  
**สำหรับ:** Development Team

---

## 🚨 Priority 1: สิ่งที่ขาดไม่ได้ (ต้องทำก่อนเริ่ม Dev)

### 1.1 Security & Authentication
```markdown
- [ ] เพิ่ม JWT Authentication สำหรับทุก API endpoint
- [ ] เพิ่ม API Rate Limiting (100 req/min ต่อ IP)
- [ ] เพิ่ม CORS configuration
- [ ] Input validation แบบ strict (Pydantic validators)
- [ ] เข้ารหัสข้อมูลส่วนตัวผู้ป่วย (PII encryption)
- [ ] ระบุ HMAC implementation สำหรับ Telegram callback ให้ชัดเจน
```

### 1.2 Database & Migrations
```markdown
- [ ] ตั้งค่า Alembic สำหรับ database migrations
- [ ] สร้าง initial migration จาก init_db.sql
- [ ] เพิ่ม database indexes:
  - (course_item_id, scheduled_time) สำหรับ idempotency check
  - (scheduled_time, status) สำหรับ scheduler queries
- [ ] ตั้งค่า SQLAlchemy connection pooling (pool_size=10, max_overflow=20)
```

### 1.3 Testing Strategy (ขั้นต่ำ 80% coverage)
```markdown
- [ ] Unit tests: Dosing logic, Adherence calculation, HMAC validation
- [ ] Integration tests: Database transactions, Concurrent scheduler
- [ ] API tests: ทุก endpoint ด้วย TestClient
- [ ] Security tests: SQL injection, callback forgery
- [ ] Performance tests: Scheduler กับ 10,000 schedules
```

---

## 🔴 Priority 2: สิ่งที่ต้องมีก่อน Production

### 2.1 Observability & Monitoring
```markdown
- [ ] เพิ่ม /health และ /ready endpoints
- [ ] Integrate Prometheus metrics
- [ ] สร้าง metrics สำคัญ:
  - medication_notifications_total
  - medication_scheduler_jobs_seconds
  - telegram_api_requests_total
- [ ] Structured logging ด้วย correlation IDs
- [ ] ตั้งค่า Alerting rules:
  - Scheduler ไม่ทำงานเกิน 5 นาที
  - Notification failure rate > 10%
  - Database connection pool ใกล้เต็ม
```

### 2.2 Error Handling & Resilience
```markdown
- [ ] Implement retry mechanism ด้วย exponential backoff (tenacity)
- [ ] เพิ่ม Circuit breaker สำหรับ Telegram API
- [ ] สร้าง failed_notifications table (Dead Letter Queue)
- [ ] Database reconnection logic ตอน startup
- [ ] Graceful shutdown handler
```

### 2.3 API Improvements
```markdown
- [ ] เพิ่ม API versioning (/api/v1/)
- [ ] Pagination สำหรับ list endpoints (default 50, max 200)
- [ ] Filtering: ?search=, ?status=, ?sort=-created_at
- [ ] ตรวจสอบ OpenAPI documentation ให้ครบถ้วน
```

### 2.4 DevOps & Deployment
```markdown
- [ ] Dockerfile (multi-stage build)
- [ ] docker-compose.yml (dev) และ docker-compose.prod.yml
- [ ] CI/CD Pipeline (GitHub Actions/GitLab CI):
  - Lint (ruff, mypy)
  - Test with coverage
  - Build and push image
  - Deploy to staging
- [ ] Environment separation (dev/staging/prod)
- [ ] Secrets management (Docker secrets หรือ AWS Secrets Manager)
```

---

## 🟡 Priority 3: ปรับปรุงเพิ่มเติม

### 3.1 Data Model Updates
```sql
-- เพิ่ม fields ที่ขาดไป
ALTER TABLE medications ADD COLUMN blister_front_image_url VARCHAR(500);
ALTER TABLE medications ADD COLUMN blister_back_image_url VARCHAR(500);
ALTER TABLE course_items ADD COLUMN prn_condition_th TEXT;

-- สร้าง notification_logs table
CREATE TABLE notification_logs (
    id SERIAL PRIMARY KEY,
    medication_log_id INTEGER REFERENCES medication_logs(id),
    telegram_message_id BIGINT,
    status VARCHAR(20),
    error_message TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Soft delete และ audit fields สำหรับทุก table
ALTER TABLE patients ADD COLUMN deleted_at TIMESTAMP;
ALTER TABLE patients ADD COLUMN created_by VARCHAR(100);
ALTER TABLE patients ADD COLUMN updated_by VARCHAR(100);
-- ทำแบบเดียวกันสำหรับ medications, courses, course_items, dose_schedules, medication_logs
```

### 3.2 Scheduler Improvements
```markdown
- [ ] เพิ่ม scheduler heartbeat table (last_run timestamp)
- [ ] พิจารณาใช้ Celery + Celery Beat แทน APScheduler
- [ ] Add jitter ให้ scheduler interval
- [ ] Document NTP synchronization requirement
```

### 3.3 Compliance & Backup
```markdown
- [ ] Audit logging middleware (log ทุก POST/PUT/DELETE)
- [ ] Data retention policy (2 ปีสำหรับ logs, 5 ปีสำหรับ medical data)
- [ ] Backup automation script พร้อม encryption
- [ ] Data export endpoint (GDPR/PDPA compliance)
```

---

## 📊 Updated Task Checklist (Complete Version)

```markdown
# Task: Medication Reminder Application (REVISED)

## Phase 1: Foundation (Week 1-2)
- [ ] Environment Variables (.env template + validation)
- [ ] Alembic database migrations
- [ ] JWT authentication middleware
- [ ] API rate limiting
- [ ] CORS configuration
- [ ] Input validation + SQL injection prevention
- [ ] Health check endpoints (/health, /ready)
- [ ] Structured logging with correlation IDs

## Phase 2: Database & Models
- [ ] SQLAlchemy models with soft delete
- [ ] Audit fields (created_by, updated_by)
- [ ] Database indexes
- [ ] Reference data seeding
- [ ] Connection pooling
- [ ] PII encryption

## Phase 3: API Development
- [ ] Patient Management (CRUD + search + pagination)
- [ ] Medication Master Data (with image upload)
- [ ] Medication Courses & Course Items
- [ ] Dose Schedules (4 types)
- [ ] Medication Logs
- [ ] Adherence calculation
- [ ] API versioning (/api/v1/)

## Phase 4: Notification & Scheduler
- [ ] Telegram Bot with retry (tenacity)
- [ ] Circuit breaker for Telegram API
- [ ] Grouped notification logic
- [ ] Idempotency check
- [ ] Secure callbacks (HMAC)
- [ ] Concurrency control (FOR UPDATE SKIP LOCKED)
- [ ] Timeout logic (auto-mark missed)
- [ ] Media group logic
- [ ] Failed notifications table (DLQ)
- [ ] Background scheduler

## Phase 5: Testing
- [ ] Unit tests (>80% coverage)
- [ ] Integration tests
- [ ] API tests
- [ ] Concurrency tests
- [ ] Load tests
- [ ] Security tests

## Phase 6: Observability
- [ ] Prometheus metrics
- [ ] Custom metrics
- [ ] Grafana dashboards
- [ ] Alerting rules

## Phase 7: DevOps
- [ ] Dockerfile (multi-stage)
- [ ] docker-compose.yml (dev + prod)
- [ ] CI/CD pipeline
- [ ] Environment separation
- [ ] Secrets management
- [ ] Backup automation

## Phase 8: Documentation
- [ ] API documentation (Swagger)
- [ ] Runbook
- [ ] Deployment guide
- [ ] Troubleshooting guide
```

---

## 🎯 สรุปตาม SWARP Principles

| Principle | สถานะปัจจุบัน | ต้องปรับปรุง |
|-----------|--------------|-------------|
| **S - Scalability** | 🟡 ปานกลาง | Document horizontal scaling approach |
| **W - Workability** | 🟢 ดี | Thai-first design OK |
| **A - Availability** | 🔴 ต่ำ | เพิ่ม redundancy, multiple scheduler instances |
| **R - Reliability** | 🟡 ปานกลาง | เพิ่ม retry, circuit breaker, DLQ |
| **P - Performance** | 🟡 ปานกลาง | เพิ่ม caching (Redis), optimize queries |

---

## ⚡ Action Items สำหรับทีม Lead

1. **รีวิว Priority 1** กับทีมก่อนเริ่ม sprint ถัดไป
2. **จัดสรรคน** สำหรับ Security + Testing (ต้องมีคนทำเฉพาะ)
3. **ตั้งค่า CI/CD pipeline** ให้เสร็จก่อน merge code เข้า main
4. **Schedule security audit** ก่อน production deployment

---

**จัดทำโดย:** AI Assistant  
**วันที่:** 17 April 2026  
**ไฟล์นี้สำหรับ:** ส่งต่อให้ทีม Development ดำเนินการแก้ไขปรับปรุง