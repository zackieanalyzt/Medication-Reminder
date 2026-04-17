-- ============================================
-- INIT
-- ============================================

CREATE SCHEMA IF NOT EXISTS medication_reminder;
SET search_path TO medication_reminder;

-- ============================================
-- ENUMS
-- ============================================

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

-- ============================================
-- PATIENTS
-- ============================================

CREATE TABLE patients (
    id BIGSERIAL PRIMARY KEY,
    full_name_th TEXT NOT NULL,
    age INT,
    gender gender_enum,
    created_at TIMESTAMP DEFAULT NOW()
);

COMMENT ON TABLE patients IS 'ข้อมูลผู้ป่วย';

-- ============================================
-- MEDICATIONS (MASTER)
-- ============================================

CREATE TABLE medications (
    id BIGSERIAL PRIMARY KEY,
    name_th TEXT NOT NULL,
    dosage_form TEXT,      -- เม็ด / แคปซูล / น้ำ / ครีม
    unit TEXT,             -- เม็ด / ml / cc / ช้อนชา
    strength TEXT,
    route TEXT,            -- oral / topical / etc
    image_url TEXT,
    blister_front_url TEXT,
    blister_back_url TEXT,
    note_th TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- ============================================
-- MEDICATION COURSES
-- ============================================

CREATE TABLE medication_courses (
    id BIGSERIAL PRIMARY KEY,
    patient_id BIGINT NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    course_name_th TEXT,
    start_date DATE NOT NULL,
    end_date DATE,
    stop_condition_th TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- ============================================
-- COURSE ITEMS (CORE LOGIC)
-- ============================================

CREATE TABLE course_items (
    id BIGSERIAL PRIMARY KEY,
    course_id BIGINT NOT NULL REFERENCES medication_courses(id) ON DELETE CASCADE,
    medication_id BIGINT NOT NULL REFERENCES medications(id),

    -- dosing
    dosing_type dosing_type_enum NOT NULL,
    dose_amount NUMERIC(10,2),

    -- interval (for interval_hours)
    interval_hours INT,

    -- PRN
    prn_condition_th TEXT,

    -- quantity
    quantity_dispensed NUMERIC(10,2),

    -- instruction
    administration_method_th TEXT NOT NULL,
    instruction_th TEXT,

    created_at TIMESTAMP DEFAULT NOW()
);

-- ============================================
-- FIXED TIME SCHEDULE
-- ============================================

CREATE TABLE dose_schedules (
    id BIGSERIAL PRIMARY KEY,
    course_item_id BIGINT NOT NULL REFERENCES course_items(id) ON DELETE CASCADE,
    time_of_day TIME NOT NULL,
    meal_type meal_type_enum,
    created_at TIMESTAMP DEFAULT NOW()
);

-- ============================================
-- MEDICATION LOGS
-- ============================================

CREATE TABLE medication_logs (
    id BIGSERIAL PRIMARY KEY,
    course_item_id BIGINT NOT NULL REFERENCES course_items(id) ON DELETE CASCADE,
    scheduled_time TIMESTAMP,
    taken_at TIMESTAMP,
    status log_status_enum,
    note_th TEXT
);

-- ============================================
-- INDEXES
-- ============================================

CREATE INDEX idx_patient ON medication_courses(patient_id);
CREATE INDEX idx_course ON course_items(course_id);
CREATE INDEX idx_schedule_time ON dose_schedules(time_of_day);
CREATE INDEX idx_logs_time ON medication_logs(scheduled_time);

-- ============================================
-- CONSTRAINTS
-- ============================================

ALTER TABLE course_items
ADD CONSTRAINT chk_dose_positive
CHECK (dose_amount IS NULL OR dose_amount > 0);

ALTER TABLE course_items
ADD CONSTRAINT chk_interval_positive
CHECK (interval_hours IS NULL OR interval_hours > 0);


CREATE TABLE medication_reminder.dosage_forms (
    id SERIAL PRIMARY KEY,
    code TEXT UNIQUE NOT NULL,
    name_th TEXT NOT NULL
);

COMMENT ON TABLE medication_reminder.dosage_forms IS 'รูปแบบยา';

CREATE TABLE medication_reminder.units (
    id SERIAL PRIMARY KEY,
    code TEXT UNIQUE NOT NULL,
    name_th TEXT NOT NULL
);

COMMENT ON TABLE medication_reminder.units IS 'หน่วยของยา';

CREATE TABLE medication_reminder.administration_methods (
    id SERIAL PRIMARY KEY,
    code TEXT UNIQUE NOT NULL,
    name_th TEXT NOT NULL
);

COMMENT ON TABLE medication_reminder.administration_methods IS 'วิธีใช้ยา';

ALTER TABLE medication_reminder.medications
ADD COLUMN dosage_form_id INT REFERENCES medication_reminder.dosage_forms(id);

ALTER TABLE medication_reminder.medications
ADD COLUMN unit_id INT REFERENCES medication_reminder.units(id);

ALTER TABLE medication_reminder.course_items
ADD COLUMN administration_method_id INT 
REFERENCES medication_reminder.administration_methods(id);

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

CREATE TABLE medication_reminder.frequency_presets (
    id SERIAL PRIMARY KEY,
    times_per_day INT,
    description_th TEXT
);

INSERT INTO medication_reminder.frequency_presets (times_per_day, description_th) VALUES
(1, 'วันละ 1 ครั้ง'),
(2, 'วันละ 2 ครั้ง'),
(3, 'วันละ 3 ครั้ง'),
(4, 'วันละ 4 ครั้ง');