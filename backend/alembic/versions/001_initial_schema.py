"""Initial schema from init_db.sql

Revision ID: 001
Revises:
Create Date: 2026-04-17 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE SCHEMA IF NOT EXISTS medication_reminder;")

    op.execute("""
        CREATE TYPE gender_enum AS ENUM ('male', 'female', 'other');
        CREATE TYPE dosing_type_enum AS ENUM (
            'fixed_per_day',
            'interval_hours',
            'fixed_time',
            'prn'
        );
        CREATE TYPE meal_type_enum AS ENUM (
            'before_meal',
            'after_meal',
            'bedtime',
            'custom'
        );
        CREATE TYPE log_status_enum AS ENUM (
            'taken',
            'skipped',
            'missed'
        );
    """)

    op.execute("""
        CREATE TABLE medication_reminder.patients (
            id BIGSERIAL PRIMARY KEY,
            full_name_th TEXT NOT NULL,
            age INT,
            gender gender_enum,
            created_at TIMESTAMP DEFAULT NOW(),
            updated_at TIMESTAMP DEFAULT NOW(),
            deleted_at TIMESTAMP,
            created_by VARCHAR(100),
            updated_by VARCHAR(100)
        );
        COMMENT ON TABLE medication_reminder.patients IS 'ข้อมูลผู้ป่วย';
    """)

    op.execute("""
        CREATE TABLE medication_reminder.medications (
            id BIGSERIAL PRIMARY KEY,
            name_th TEXT NOT NULL,
            dosage_form TEXT,
            unit TEXT,
            strength TEXT,
            route TEXT,
            image_url TEXT,
            blister_front_url TEXT,
            blister_back_url TEXT,
            note_th TEXT,
            created_at TIMESTAMP DEFAULT NOW(),
            updated_at TIMESTAMP DEFAULT NOW(),
            deleted_at TIMESTAMP,
            created_by VARCHAR(100),
            updated_by VARCHAR(100)
        );
    """)

    op.execute("""
        CREATE TABLE medication_reminder.medication_courses (
            id BIGSERIAL PRIMARY KEY,
            patient_id BIGINT NOT NULL REFERENCES medication_reminder.patients(id) ON DELETE CASCADE,
            course_name_th TEXT,
            start_date DATE NOT NULL,
            end_date DATE,
            stop_condition_th TEXT,
            is_active BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT NOW(),
            updated_at TIMESTAMP DEFAULT NOW(),
            deleted_at TIMESTAMP,
            created_by VARCHAR(100),
            updated_by VARCHAR(100)
        );
    """)

    op.execute("""
        CREATE TABLE medication_reminder.course_items (
            id BIGSERIAL PRIMARY KEY,
            course_id BIGINT NOT NULL REFERENCES medication_reminder.medication_courses(id) ON DELETE CASCADE,
            medication_id BIGINT NOT NULL REFERENCES medication_reminder.medications(id),
            dosing_type dosing_type_enum NOT NULL,
            dose_amount NUMERIC(10,2),
            interval_hours INT,
            prn_condition_th TEXT,
            quantity_dispensed NUMERIC(10,2),
            administration_method_th TEXT NOT NULL,
            instruction_th TEXT,
            created_at TIMESTAMP DEFAULT NOW(),
            updated_at TIMESTAMP DEFAULT NOW(),
            deleted_at TIMESTAMP,
            created_by VARCHAR(100),
            updated_by VARCHAR(100)
        );
    """)

    op.execute("""
        CREATE TABLE medication_reminder.dose_schedules (
            id BIGSERIAL PRIMARY KEY,
            course_item_id BIGINT NOT NULL REFERENCES medication_reminder.course_items(id) ON DELETE CASCADE,
            time_of_day TIME NOT NULL,
            meal_type meal_type_enum,
            created_at TIMESTAMP DEFAULT NOW(),
            updated_at TIMESTAMP DEFAULT NOW()
        );
    """)

    op.execute("""
        CREATE TABLE medication_reminder.medication_logs (
            id BIGSERIAL PRIMARY KEY,
            course_item_id BIGINT NOT NULL REFERENCES medication_reminder.course_items(id) ON DELETE CASCADE,
            scheduled_time TIMESTAMP,
            taken_at TIMESTAMP,
            status log_status_enum,
            note_th TEXT,
            created_at TIMESTAMP DEFAULT NOW(),
            updated_at TIMESTAMP DEFAULT NOW()
        );
    """)

    op.execute("""
        CREATE INDEX idx_patient ON medication_reminder.medication_courses(patient_id);
        CREATE INDEX idx_course ON medication_reminder.course_items(course_id);
        CREATE INDEX idx_schedule_time ON medication_reminder.dose_schedules(time_of_day);
        CREATE INDEX idx_logs_time ON medication_reminder.medication_logs(scheduled_time);
        CREATE INDEX idx_logs_course_item_scheduled ON medication_reminder.medication_logs(course_item_id, scheduled_time);
        CREATE INDEX idx_logs_status_scheduled ON medication_reminder.medication_logs(status, scheduled_time);
    """)

    op.execute("""
        ALTER TABLE medication_reminder.course_items
        ADD CONSTRAINT chk_dose_positive
        CHECK (dose_amount IS NULL OR dose_amount > 0);

        ALTER TABLE medication_reminder.course_items
        ADD CONSTRAINT chk_interval_positive
        CHECK (interval_hours IS NULL OR interval_hours > 0);
    """)

    op.execute("""
        CREATE TABLE medication_reminder.dosage_forms (
            id SERIAL PRIMARY KEY,
            code TEXT UNIQUE NOT NULL,
            name_th TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT NOW(),
            updated_at TIMESTAMP DEFAULT NOW()
        );
        COMMENT ON TABLE medication_reminder.dosage_forms IS 'รูปแบบยา';

        CREATE TABLE medication_reminder.units (
            id SERIAL PRIMARY KEY,
            code TEXT UNIQUE NOT NULL,
            name_th TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT NOW(),
            updated_at TIMESTAMP DEFAULT NOW()
        );
        COMMENT ON TABLE medication_reminder.units IS 'หน่วยของยา';

        CREATE TABLE medication_reminder.administration_methods (
            id SERIAL PRIMARY KEY,
            code TEXT UNIQUE NOT NULL,
            name_th TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT NOW(),
            updated_at TIMESTAMP DEFAULT NOW()
        );
        COMMENT ON TABLE medication_reminder.administration_methods IS 'วิธีใช้ยา';
    """)

    op.execute("""
        ALTER TABLE medication_reminder.medications
        ADD COLUMN dosage_form_id INT REFERENCES medication_reminder.dosage_forms(id);

        ALTER TABLE medication_reminder.medications
        ADD COLUMN unit_id INT REFERENCES medication_reminder.units(id);

        ALTER TABLE medication_reminder.course_items
        ADD COLUMN administration_method_id INT
        REFERENCES medication_reminder.administration_methods(id);
    """)

    op.execute("""
        INSERT INTO medication_reminder.dosage_forms (code, name_th) VALUES
        ('tablet', 'ยาเม็ด'),
        ('capsule', 'แคปซูล'),
        ('syrup', 'ยาน้ำ'),
        ('cream', 'ยาครีม'),
        ('ointment', 'ยาขี้ผึ้ง'),
        ('eye_drop', 'ยาหยอดตา'),
        ('inhaler', 'ยาพ่น');

        INSERT INTO medication_reminder.units (code, name_th) VALUES
        ('tablet', 'เม็ด'),
        ('capsule', 'แคปซูล'),
        ('ml', 'มิลลิลิตร'),
        ('cc', 'ซีซี'),
        ('tsp', 'ช้อนชา'),
        ('tbsp', 'ช้อนโต๊ะ'),
        ('drop', 'หยด');

        INSERT INTO medication_reminder.administration_methods (code, name_th) VALUES
        ('oral', 'รับประทาน'),
        ('topical', 'ทา'),
        ('ophthalmic', 'หยอดตา'),
        ('inhalation', 'พ่น'),
        ('nasal', 'พ่นจมูก');
    """)

    op.execute("""
        CREATE TABLE medication_reminder.frequency_presets (
            id SERIAL PRIMARY KEY,
            times_per_day INT,
            description_th TEXT,
            created_at TIMESTAMP DEFAULT NOW(),
            updated_at TIMESTAMP DEFAULT NOW()
        );

        INSERT INTO medication_reminder.frequency_presets (times_per_day, description_th) VALUES
        (1, 'วันละ 1 ครั้ง'),
        (2, 'วันละ 2 ครั้ง'),
        (3, 'วันละ 3 ครั้ง'),
        (4, 'วันละ 4 ครั้ง');
    """)


    op.execute("""
        CREATE TABLE medication_reminder.failed_notifications (
            id BIGSERIAL PRIMARY KEY,
            medication_log_id BIGINT NOT NULL,
            course_item_id BIGINT NOT NULL,
            telegram_message_id BIGINT,
            status VARCHAR(50) NOT NULL,
            error_message TEXT,
            retry_count INT DEFAULT 0,
            last_retry_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT NOW(),
            updated_at TIMESTAMP DEFAULT NOW()
        );
        CREATE INDEX idx_failed_notif_log ON medication_reminder.failed_notifications(medication_log_id);
        CREATE INDEX idx_failed_notif_status ON medication_reminder.failed_notifications(status);
    """)

    op.execute("""
        CREATE TABLE medication_reminder.scheduler_heartbeat (
            id BIGSERIAL PRIMARY KEY,
            scheduler_name VARCHAR(100) UNIQUE NOT NULL,
            last_run TIMESTAMP,
            created_at TIMESTAMP DEFAULT NOW(),
            updated_at TIMESTAMP DEFAULT NOW()
        );
        CREATE INDEX idx_scheduler_heartbeat_name ON medication_reminder.scheduler_heartbeat(scheduler_name);
    """)


def downgrade() -> None:
    op.execute("DROP SCHEMA medication_reminder CASCADE;")
