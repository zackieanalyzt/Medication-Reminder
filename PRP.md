# 🧾 PRODUCT REQUIREMENTS & PLAN (PRP)

## Project: Medication Reminder

## Version: 1.0 (Production Ready)

## Date: 17 April 2026

---

# 🌏 1. PRODUCT OVERVIEW

## EN

Medication Reminder is a backend-driven system that manages medication schedules and sends reminders via Telegram. It supports flexible dosing, Thai-first content, image attachments, and adherence tracking.

## TH

ระบบ Medication Reminder เป็นระบบสำหรับจัดการการใช้ยาและแจ้งเตือนผ่าน Telegram รองรับการตั้งค่าการใช้ยาแบบยืดหยุ่น (หลายรูปแบบ) ใช้ภาษาไทยเป็นหลัก และสามารถติดตามการใช้ยาได้

---

# 🎯 2. PRODUCT GOALS

## Primary Goals

* ลดการลืมใช้ยา
* เพิ่ม adherence
* ให้ข้อมูลยาเข้าใจง่าย (ข้อความ + รูป)

## Secondary Goals

* เก็บข้อมูลเพื่อวิเคราะห์
* รองรับการขยายในอนาคต

---

# 👥 3. TARGET USERS

* ผู้ป่วยทั่วไป
* ผู้ดูแลผู้ป่วย
* บุคลากรทางการแพทย์ (future)

---

# 🧠 4. CORE FEATURES

## 4.1 Patient Management

* ชื่อ (ภาษาไทย)
* อายุ
* เพศ

## 4.2 Medication Management

* ชื่อยา (TH)
* รูปแบบยา
* หน่วย
* รูปภาพ (เม็ด / แผงหน้า / แผงหลัง)

## 4.3 Flexible Dosing

รองรับ:

* วันละ X ครั้ง
* ทุก X ชั่วโมง
* เวลาตายตัว
* ใช้เมื่อมีอาการ (PRN)

## 4.4 Administration

* รับประทาน / ทา / หยอด / พ่น
* ก่อนอาหาร / หลังอาหาร / ก่อนนอน

## 4.5 Notification

* Telegram Bot
* ข้อความ + รูป

## 4.6 Adherence Tracking

* taken / skipped / missed

---

# 🔁 5. USER FLOW

1. สร้างผู้ป่วย
2. เพิ่มยา
3. ตั้งค่าการใช้ยา
4. ระบบตั้ง schedule
5. ส่งแจ้งเตือน
6. บันทึกผลการใช้ยา

---

# 🧩 6. FUNCTIONAL REQUIREMENTS

| ID    | Description          |
| ----- | -------------------- |
| FR-01 | จัดการผู้ป่วย        |
| FR-02 | จัดการยา             |
| FR-03 | รองรับ dosing 4 แบบ  |
| FR-04 | ตั้งเวลาและมื้ออาหาร |
| FR-05 | ส่งแจ้งเตือน         |
| FR-06 | บันทึกการใช้ยา       |
| FR-07 | รองรับรูปภาพ         |

---

# ⚙️ 7. NON-FUNCTIONAL REQUIREMENTS

* API < 300 ms
* Retry 3 ครั้ง
* ไม่มี hardcode
* รองรับ scaling

---

# 🧱 8. SYSTEM ARCHITECTURE

* API (FastAPI)
* Scheduler (cron/worker)
* PostgreSQL
* Telegram Bot
* Storage (Local/S3)

---

# 🔐 9. CONFIG MANAGEMENT

Environment Variables:

* DATABASE_URL
* TELEGRAM_BOT_TOKEN
* TELEGRAM_CHAT_ID
* TIMEZONE
* STORAGE_PATH

---

# 🧬 10. DATA MODEL (SUMMARY)

Core Tables:

* patients
* medications
* medication_courses
* course_items
* dose_schedules
* medication_logs
* reference tables

---

# 🔁 11. SCHEDULER DESIGN

* Run ทุก 60 วินาที
* Query งานที่ถึงเวลา
* ส่ง Telegram
* log result

---

# 📩 12. MESSAGE FORMAT

ตัวอย่าง:

👤 ผู้ป่วย: นายสมชาย
⏰ เวลา 08:00
🍳 หลังอาหารเช้า

💊 ยา:

* พาราเซตามอล 500 mg → 1 เม็ด
* ยาทา → ทาบางๆ

❤️ กรุณาอย่าลืมใช้ยา

---

# 🧪 13. TEST PLAN

* Unit test
* Integration test
* E2E test (scheduler)

---

# 🔄 14. SDLC PLAN

## Phase 1: Design

* PRD
* Schema
* API Spec

## Phase 2: Build

* Backend
* Scheduler
* Telegram

## Phase 3: Test

* QA + UAT

## Phase 4: Deploy

* Docker + CI/CD

---

# 📅 15. DELIVERY PLAN

## Sprint 1 (Week 1-2)

* DB Schema
* API: patient + medication

## Sprint 2 (Week 3-4)

* course + dosing
* scheduler

## Sprint 3 (Week 5)

* notification
* logging

## Sprint 4 (Week 6)

* testing + deploy

---

# 👨‍💻 16. ENGINEERING GUIDELINES

* Clean Architecture
* SOLID principles
* Config-driven
* No hardcode
* Use migration tools

---

# 🧠 17. SWARP PRINCIPLES

| Principle | Description |
| --------- | ----------- |
| S         | Scalable    |
| W         | Workable    |
| A         | Available   |
| R         | Reliable    |
| P         | Performant  |

---

# ⚠️ 18. RISKS

| Risk            | Mitigation |
| --------------- | ---------- |
| แจ้งเตือนไม่ถึง | retry      |
| ตั้งเวลาผิด     | validation |
| Telegram ล่ม    | log        |

---

# 🎯 19. SUCCESS METRICS

* % การแจ้งเตือนสำเร็จ
* % การใช้ยาตรงเวลา
* error rate

---

# ✅ 20. DEFINITION OF DONE

* deploy ได้
* test ผ่าน
* ไม่มี hardcode
* document ครบ

---

# 🔮 21. FUTURE ROADMAP

* multi-user
* mobile app
* BI dashboard
* AI adherence

```
```
