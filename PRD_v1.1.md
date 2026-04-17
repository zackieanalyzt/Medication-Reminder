# 🧾 PRODUCT REQUIREMENTS DOCUMENT (PRD)

## Project: Medication Reminder

## Version: 2.0 (Thai-First, Production-Ready)

## Date: 17 April 2026

---

# 🌏 1. OVERVIEW / ภาพรวมระบบ

## EN

Medication Reminder is a backend-driven system designed to manage medication courses and send reminders via Telegram. The system supports structured dosing, images, flexible usage patterns, and adherence tracking.

## TH

ระบบ Medication Reminder เป็นระบบบริหารจัดการการใช้ยา และแจ้งเตือนผ่าน Telegram รองรับการตั้งค่าการใช้ยาแบบยืดหยุ่น แนบรูปยา และติดตามพฤติกรรมการใช้ยา

---

# 🎯 2. OBJECTIVES / วัตถุประสงค์

## EN

* Improve medication adherence
* Reduce missed doses
* Provide clear instructions with images
* Enable analytics and monitoring

## TH

* ลดการลืมทานยา
* เพิ่มความถูกต้องในการใช้ยา
* แสดงข้อมูลยาอย่างชัดเจน
* รองรับการวิเคราะห์ข้อมูลในอนาคต

---

# 🧠 3. CORE CONCEPTS

## EN

* Patient
* Medication
* Medication Course
* Course Item
* Dose Schedule
* Medication Log

## TH

* ผู้ป่วย
* ยา
* คอร์สการรักษา
* รายการยาในคอร์ส
* ตารางเวลาใช้ยา
* บันทึกการใช้ยา

---

# 🔁 4. USER WORKFLOW

## TH (Primary)

1. ป้อนข้อมูลผู้ป่วย (ชื่อ อายุ เพศ)
2. เพิ่มข้อมูลยา (ชื่อยา รูปแบบยา รูปภาพ)
3. กำหนดวิธีใช้ยา

   * วันละ X ครั้ง
   * ทุก X ชั่วโมง
   * เวลาเฉพาะ
   * ใช้เมื่อมีอาการ (PRN)
4. ระบุหน่วยยา (เม็ด / ml / ช้อนชา)
5. ระบุจำนวนยาที่ได้รับ
6. ระบบแจ้งเตือนอัตโนมัติ

## EN

1. Create patient profile
2. Add medication details
3. Configure dosing pattern
4. Define unit and quantity
5. System triggers reminders
6. Log adherence

---

# 🧩 5. FUNCTIONAL REQUIREMENTS

## FR-01 Patient Management

* full_name_th, age, gender

## FR-02 Medication Management

* name_th, dosage_form, unit
* image_url, blister images

## FR-03 Flexible Dosing

* FIXED_PER_DAY
* INTERVAL_HOURS
* FIXED_TIME
* PRN

## FR-04 Administration

* before_meal, after_meal, bedtime, custom

## FR-05 Quantity Tracking

* quantity_dispensed

## FR-06 Notification

* Telegram integration
* text + images

## FR-07 Adherence Logging

* taken / skipped / missed

---

# ⚙️ 6. NON-FUNCTIONAL REQUIREMENTS

## Performance

* <300ms API latency

## Reliability

* Retry mechanism (3 attempts)

## Security

* No hardcoded secrets
* Use ENV / secret manager

## Scalability

* Stateless services
* Horizontal scaling

## Maintainability

* Clean architecture
* Modular design

---

# 🧱 7. SYSTEM ARCHITECTURE

## Components

* API Service (FastAPI)
* Scheduler
* Notification Service
* PostgreSQL Database
* File Storage

## Architecture Style

* Layered Architecture
* Domain-Driven Design
* Config-Driven (12-Factor)

---

# 🔄 8. SDLC PROCESS

## Phases

1. Requirement Analysis
2. System Design
3. Implementation
4. Testing
5. Deployment
6. Maintenance

## Deliverables

* PRD
* DB Schema
* API Spec
* Test Cases

---

# 🧪 9. TESTING STRATEGY

* Unit Testing
* Integration Testing
* End-to-End Testing

---

# 🧠 10. SOFTWARE ENGINEERING PRINCIPLES

* Separation of Concerns
* Single Responsibility Principle
* Dependency Injection
* Idempotent Operations
* Config over Code

---

# 🔐 11. CONFIGURATION MANAGEMENT

## MUST NOT HARD CODE

Required Config:

* DATABASE_URL
* TELEGRAM_BOT_TOKEN
* TELEGRAM_CHAT_ID
* TIMEZONE
* STORAGE_PATH

---

# 🧬 12. DATA MODEL SUMMARY

Tables:

* patients
* medications
* medication_courses
* course_items
* dose_schedules
* medication_logs

---

# 🔁 13. SCHEDULER DESIGN

* Runs every N seconds
* Fetch due schedules
* Generate message
* Send notification
* Log result

---

# 📩 14. NOTIFICATION DESIGN

## Message Structure

* Patient Name
* Time & Date
* Meal Context
* Medication List
* Instructions

---

# ⚠️ 15. ERROR HANDLING

* Retry with backoff
* Logging all failures
* Graceful degradation

---

# 📊 16. LOGGING & MONITORING

* API logs
* Scheduler logs
* Notification logs

Metrics:

* success rate
* failure rate
* adherence %

---

# 🚀 17. DEPLOYMENT

* Docker-based
* CI/CD pipeline
* Dev / Staging / Prod

---

# 🧠 18. SWARP PRINCIPLES

## S – Scalability

รองรับการขยายระบบ

## W – Workability

ใช้งานง่าย ตรงกับ workflow จริง

## A – Availability

ระบบต้องทำงานต่อเนื่อง

## R – Reliability

ข้อมูลถูกต้อง ไม่ผิดพลาด

## P – Performance

ตอบสนองรวดเร็ว

---

# ⚠️ 19. RISKS

| Risk                | Mitigation |
| ------------------- | ---------- |
| Missed notification | Retry      |
| Wrong schedule      | Validation |
| External failure    | Logging    |

---

# 🎯 20. ACCEPTANCE CRITERIA

* แจ้งเตือนถูกต้อง
* รองรับ dosing ครบ
* ไม่มี hardcode
* ระบบเสถียร

---

# ✅ 21. DEFINITION OF DONE

* Code reviewed
* Tests passed
* Config externalized
* Deployable
* Documented

---

# 🔮 22. FUTURE ROADMAP

* Multi-user support
* Mobile app
* OCR ingestion
* BI dashboard

```
```
