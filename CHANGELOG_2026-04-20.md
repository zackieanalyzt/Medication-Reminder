# Changelog 2026-04-20

อัปเดตล่าสุด: 2026-04-20 22:14:01 +07

## สรุปภาพรวม

วันนี้โฟกัสหลักอยู่ที่ `backend` และการทำให้ระบบ Telegram ใช้งานได้จริงในระดับส่งข้อความออกได้ รวมถึงแก้ test suite ที่เดิม fail จำนวนมากให้กลับมาผ่านทั้งหมด

สถานะล่าสุด:

- Backend test suite ผ่านทั้งหมด
- Telegram bot เชื่อมต่อได้สำเร็จ
- ส่ง test message ไป Telegram ได้จริงหลัง rotate token
- ยังไม่ได้ตั้ง webhook จริง เพราะยังไม่มี public URL

## สิ่งที่ทำเสร็จแล้ว

### 1. แก้ backend test suite จนผ่านทั้งหมด

ก่อนแก้:

- `pytest` fail/error จำนวนมาก
- ปัญหาหลักมาจาก model/schema ผูกกับ PostgreSQL schema แบบตายตัว ทำให้ SQLite test DB ใช้งานไม่ได้
- มี bug ใน health check และ resilience logic

หลังแก้:

- รัน `./venv/bin/python -m pytest`
- ผลลัพธ์ล่าสุด: `78 passed`

ประเด็นที่แก้:

- ทำให้ model รองรับทั้ง PostgreSQL และ SQLite test DB
- ปรับ `MedicationLog` ให้สอดคล้องกับ migration/router/tests โดยใช้ `course_item_id`
- แก้ `health check` ให้ใช้ `text("SELECT 1")` ตาม SQLAlchemy 2.x
- แก้ logic ใน `HealthCheck.check()` ไม่ให้ `await` ค่าที่เป็น non-awaitable
- เพิ่มการ register `courses.router` ในแอป
- เพิ่ม validation ของ patient data
- ปรับพฤติกรรม pagination limit ให้สอดคล้องกับ tests

### 2. เตรียม Telegram integration ให้ใช้งานจริงได้

สิ่งที่เพิ่ม/ปรับ:

- เพิ่ม endpoint ตรวจสถานะ bot:
  - `GET /api/v1/telegram/status`
- เพิ่ม endpoint ตั้ง webhook:
  - `POST /api/v1/telegram/setup-webhook`
- เพิ่ม endpoint ส่งข้อความทดสอบ:
  - `POST /api/v1/telegram/test-message`
- รองรับการผูก Telegram chat กับ patient ผ่านคำสั่ง:
  - `/start`
  - `/link PATIENT_ID`
  - `/unlink`
- ปรับ scheduler ให้หา `chat_id` จาก `TelegramUser` อัตโนมัติ
- ปรับ callback button ให้ผูกกับ `log.id` จริง
- รองรับ webhook auth ทั้ง:
  - `X-Telegram-Bot-Api-Secret-Token`
  - legacy `X-Signature`

### 3. ทดสอบ Telegram ฝั่งส่งข้อความสำเร็จ

สิ่งที่ยืนยันแล้ว:

- `GET /api/v1/telegram/status` ตอบว่า bot connected
- อ่าน `chat_id` จาก `getUpdates` ได้
- `POST /api/v1/telegram/test-message` ส่งข้อความเข้า Telegram ได้จริง
- หลัง rotate token แล้วยังทดสอบส่งข้อความสำเร็จ

หมายเหตุ:

- `bot_id` และ `bot_username` ไม่เปลี่ยนหลัง rotate token เพราะเป็นบอทตัวเดิม
- เปลี่ยนเฉพาะ token ที่ใช้เรียก API

## สถานะปัจจุบันของ Telegram

พร้อมใช้งานแล้วในส่วน:

- เชื่อม bot token
- ส่งข้อความออกจากระบบไป Telegram
- จัดเตรียม endpoint สำหรับ webhook
- จัดเตรียม flow `/link` และ callback

ยังไม่ทดสอบครบในส่วน:

- webhook จริงจาก Telegram เข้าระบบ
- callback buttons จาก Telegram กลับเข้า backend
- flow เต็มของ reminder scheduler ผ่าน public URL

สาเหตุ:

- ตอนนี้ยังไม่มี `TELEGRAM_WEBHOOK_URL` ที่เป็น public URL จริง

## ไฟล์ที่มีการแก้ไขสำคัญ

### Backend logic

- [main.py](/Users/chin/Medication-Reminder/backend/main.py:1)
- [config.py](/Users/chin/Medication-Reminder/backend/config.py:1)
- [background_scheduler.py](/Users/chin/Medication-Reminder/backend/background_scheduler.py:1)
- [failed_notifications_handler.py](/Users/chin/Medication-Reminder/backend/failed_notifications_handler.py:1)
- [resilience.py](/Users/chin/Medication-Reminder/backend/resilience.py:1)

### Models

- [base.py](/Users/chin/Medication-Reminder/backend/models/base.py:1)
- [patient.py](/Users/chin/Medication-Reminder/backend/models/patient.py:1)
- [medication.py](/Users/chin/Medication-Reminder/backend/models/medication.py:1)
- [course.py](/Users/chin/Medication-Reminder/backend/models/course.py:1)
- [schedule.py](/Users/chin/Medication-Reminder/backend/models/schedule.py:1)
- [log.py](/Users/chin/Medication-Reminder/backend/models/log.py:1)
- [notification.py](/Users/chin/Medication-Reminder/backend/models/notification.py:1)
- [patient_medication.py](/Users/chin/Medication-Reminder/backend/models/patient_medication.py:1)
- [telegram_user.py](/Users/chin/Medication-Reminder/backend/models/telegram_user.py:1)

### Routers / Schemas / Services

- [health.py](/Users/chin/Medication-Reminder/backend/routers/health.py:1)
- [patients.py](/Users/chin/Medication-Reminder/backend/routers/patients.py:1)
- [telegram.py](/Users/chin/Medication-Reminder/backend/routers/telegram.py:1)
- [patient.py](/Users/chin/Medication-Reminder/backend/schemas/patient.py:1)
- [telegram.py](/Users/chin/Medication-Reminder/backend/schemas/telegram.py:1)
- [scheduler.py](/Users/chin/Medication-Reminder/backend/services/scheduler.py:1)
- [telegram.py](/Users/chin/Medication-Reminder/backend/services/telegram.py:1)

### Documentation

- [API_ENDPOINTS.md](/Users/chin/Medication-Reminder/backend/API_ENDPOINTS.md:1)
- [QUICK_START.md](/Users/chin/Medication-Reminder/backend/QUICK_START.md:1)
- [TELEGRAM_SETUP.md](/Users/chin/Medication-Reminder/backend/TELEGRAM_SETUP.md:1)
- [.env.example](/Users/chin/Medication-Reminder/backend/.env.example:1)

## วิธีตรวจสอบสถานะที่ทำได้ตอนนี้

### Backend tests

```bash
cd /Users/chin/Medication-Reminder/backend
./venv/bin/python -m pytest
```

คาดหวังผล:

```text
78 passed
```

### Telegram status

```bash
curl http://127.0.0.1:8000/api/v1/telegram/status
```

### Telegram test message

```bash
curl -X POST http://127.0.0.1:8000/api/v1/telegram/test-message \
  -H "Content-Type: application/json" \
  -d '{"chat_id":5039013498,"text":"ทดสอบระบบแจ้งเตือนยา"}'
```

## สิ่งที่ควรทำต่อพรุ่งนี้

ลำดับที่แนะนำ:

1. ตั้ง public tunnel ชั่วคราว เช่น `ngrok http 8000`
2. ใส่ `TELEGRAM_WEBHOOK_URL` จริงใน `backend/.env`
3. เรียก `POST /api/v1/telegram/setup-webhook`
4. ทดสอบใน Telegram:
   - `/start`
   - `/link PATIENT_ID`
5. ทดสอบ callback ปุ่ม:
   - กินแล้ว
   - เลื่อน 30 นาที
   - ข้ามไป
6. ถ้าผ่านครบ ค่อยลอง flow reminder จาก scheduler แบบ end-to-end

## ข้อควรระวัง

- token และ webhook secret เคยถูกแสดงในแชตระหว่างทดสอบ ควรถือว่าค่าก่อนหน้าไม่ปลอดภัย
- หากมีการ rotate ใหม่อีกครั้ง ต้อง restart backend เพื่อให้โหลดค่า env ใหม่
- `TELEGRAM_WEBHOOK_URL` ยังไม่ได้ตั้งค่าจริงในตอนปิดงานวันนี้

## หมายเหตุ

- มีไฟล์ generated บางส่วนจากการทดสอบ เช่น `backend/coverage.xml` และ `frontend/dist/`
- ยังมี warnings แบบ deprecation บางรายการ แต่ไม่กระทบการทำงานหลัก ณ ตอนนี้
