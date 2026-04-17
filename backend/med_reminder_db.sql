--
-- PostgreSQL database dump
--

\restrict 2spLMBOgjMxo200GqCa8KNC6odjwiM5uNEjdfZ0iNKVZSYrPXovTfGdtlmxWWFw

-- Dumped from database version 15.14 (Debian 15.14-0+deb12u1)
-- Dumped by pg_dump version 15.14 (Debian 15.14-0+deb12u1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: medication_reminder; Type: SCHEMA; Schema: -; Owner: postgres
--

CREATE SCHEMA medication_reminder;


ALTER SCHEMA medication_reminder OWNER TO postgres;

--
-- Name: dosing_type_enum; Type: TYPE; Schema: medication_reminder; Owner: postgres
--

CREATE TYPE medication_reminder.dosing_type_enum AS ENUM (
    'fixed_per_day',
    'interval_hours',
    'fixed_time',
    'prn'
);


ALTER TYPE medication_reminder.dosing_type_enum OWNER TO postgres;

--
-- Name: gender_enum; Type: TYPE; Schema: medication_reminder; Owner: postgres
--

CREATE TYPE medication_reminder.gender_enum AS ENUM (
    'male',
    'female',
    'other'
);


ALTER TYPE medication_reminder.gender_enum OWNER TO postgres;

--
-- Name: log_status_enum; Type: TYPE; Schema: medication_reminder; Owner: postgres
--

CREATE TYPE medication_reminder.log_status_enum AS ENUM (
    'taken',
    'skipped',
    'missed'
);


ALTER TYPE medication_reminder.log_status_enum OWNER TO postgres;

--
-- Name: meal_type_enum; Type: TYPE; Schema: medication_reminder; Owner: postgres
--

CREATE TYPE medication_reminder.meal_type_enum AS ENUM (
    'before_meal',
    'after_meal',
    'bedtime',
    'custom'
);


ALTER TYPE medication_reminder.meal_type_enum OWNER TO postgres;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: administration_methods; Type: TABLE; Schema: medication_reminder; Owner: postgres
--

CREATE TABLE medication_reminder.administration_methods (
    id integer NOT NULL,
    code text NOT NULL,
    name_th text NOT NULL
);


ALTER TABLE medication_reminder.administration_methods OWNER TO postgres;

--
-- Name: TABLE administration_methods; Type: COMMENT; Schema: medication_reminder; Owner: postgres
--

COMMENT ON TABLE medication_reminder.administration_methods IS 'วิธีใช้ยา';


--
-- Name: administration_methods_id_seq; Type: SEQUENCE; Schema: medication_reminder; Owner: postgres
--

CREATE SEQUENCE medication_reminder.administration_methods_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE medication_reminder.administration_methods_id_seq OWNER TO postgres;

--
-- Name: administration_methods_id_seq; Type: SEQUENCE OWNED BY; Schema: medication_reminder; Owner: postgres
--

ALTER SEQUENCE medication_reminder.administration_methods_id_seq OWNED BY medication_reminder.administration_methods.id;


--
-- Name: course_items; Type: TABLE; Schema: medication_reminder; Owner: postgres
--

CREATE TABLE medication_reminder.course_items (
    id bigint NOT NULL,
    course_id bigint NOT NULL,
    medication_id bigint NOT NULL,
    dosing_type medication_reminder.dosing_type_enum NOT NULL,
    dose_amount numeric(10,2),
    interval_hours integer,
    prn_condition_th text,
    quantity_dispensed numeric(10,2),
    administration_method_th text NOT NULL,
    instruction_th text,
    created_at timestamp without time zone DEFAULT now(),
    administration_method_id integer,
    CONSTRAINT chk_dose_positive CHECK (((dose_amount IS NULL) OR (dose_amount > (0)::numeric))),
    CONSTRAINT chk_interval_positive CHECK (((interval_hours IS NULL) OR (interval_hours > 0)))
);


ALTER TABLE medication_reminder.course_items OWNER TO postgres;

--
-- Name: course_items_id_seq; Type: SEQUENCE; Schema: medication_reminder; Owner: postgres
--

CREATE SEQUENCE medication_reminder.course_items_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE medication_reminder.course_items_id_seq OWNER TO postgres;

--
-- Name: course_items_id_seq; Type: SEQUENCE OWNED BY; Schema: medication_reminder; Owner: postgres
--

ALTER SEQUENCE medication_reminder.course_items_id_seq OWNED BY medication_reminder.course_items.id;


--
-- Name: dosage_forms; Type: TABLE; Schema: medication_reminder; Owner: postgres
--

CREATE TABLE medication_reminder.dosage_forms (
    id integer NOT NULL,
    code text NOT NULL,
    name_th text NOT NULL
);


ALTER TABLE medication_reminder.dosage_forms OWNER TO postgres;

--
-- Name: TABLE dosage_forms; Type: COMMENT; Schema: medication_reminder; Owner: postgres
--

COMMENT ON TABLE medication_reminder.dosage_forms IS 'รูปแบบยา';


--
-- Name: dosage_forms_id_seq; Type: SEQUENCE; Schema: medication_reminder; Owner: postgres
--

CREATE SEQUENCE medication_reminder.dosage_forms_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE medication_reminder.dosage_forms_id_seq OWNER TO postgres;

--
-- Name: dosage_forms_id_seq; Type: SEQUENCE OWNED BY; Schema: medication_reminder; Owner: postgres
--

ALTER SEQUENCE medication_reminder.dosage_forms_id_seq OWNED BY medication_reminder.dosage_forms.id;


--
-- Name: dose_schedules; Type: TABLE; Schema: medication_reminder; Owner: postgres
--

CREATE TABLE medication_reminder.dose_schedules (
    id bigint NOT NULL,
    course_item_id bigint NOT NULL,
    time_of_day time without time zone NOT NULL,
    meal_type medication_reminder.meal_type_enum,
    created_at timestamp without time zone DEFAULT now()
);


ALTER TABLE medication_reminder.dose_schedules OWNER TO postgres;

--
-- Name: dose_schedules_id_seq; Type: SEQUENCE; Schema: medication_reminder; Owner: postgres
--

CREATE SEQUENCE medication_reminder.dose_schedules_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE medication_reminder.dose_schedules_id_seq OWNER TO postgres;

--
-- Name: dose_schedules_id_seq; Type: SEQUENCE OWNED BY; Schema: medication_reminder; Owner: postgres
--

ALTER SEQUENCE medication_reminder.dose_schedules_id_seq OWNED BY medication_reminder.dose_schedules.id;


--
-- Name: frequency_presets; Type: TABLE; Schema: medication_reminder; Owner: postgres
--

CREATE TABLE medication_reminder.frequency_presets (
    id integer NOT NULL,
    times_per_day integer,
    description_th text
);


ALTER TABLE medication_reminder.frequency_presets OWNER TO postgres;

--
-- Name: frequency_presets_id_seq; Type: SEQUENCE; Schema: medication_reminder; Owner: postgres
--

CREATE SEQUENCE medication_reminder.frequency_presets_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE medication_reminder.frequency_presets_id_seq OWNER TO postgres;

--
-- Name: frequency_presets_id_seq; Type: SEQUENCE OWNED BY; Schema: medication_reminder; Owner: postgres
--

ALTER SEQUENCE medication_reminder.frequency_presets_id_seq OWNED BY medication_reminder.frequency_presets.id;


--
-- Name: medication_courses; Type: TABLE; Schema: medication_reminder; Owner: postgres
--

CREATE TABLE medication_reminder.medication_courses (
    id bigint NOT NULL,
    patient_id bigint NOT NULL,
    course_name_th text,
    start_date date NOT NULL,
    end_date date,
    stop_condition_th text,
    is_active boolean DEFAULT true,
    created_at timestamp without time zone DEFAULT now()
);


ALTER TABLE medication_reminder.medication_courses OWNER TO postgres;

--
-- Name: medication_courses_id_seq; Type: SEQUENCE; Schema: medication_reminder; Owner: postgres
--

CREATE SEQUENCE medication_reminder.medication_courses_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE medication_reminder.medication_courses_id_seq OWNER TO postgres;

--
-- Name: medication_courses_id_seq; Type: SEQUENCE OWNED BY; Schema: medication_reminder; Owner: postgres
--

ALTER SEQUENCE medication_reminder.medication_courses_id_seq OWNED BY medication_reminder.medication_courses.id;


--
-- Name: medication_logs; Type: TABLE; Schema: medication_reminder; Owner: postgres
--

CREATE TABLE medication_reminder.medication_logs (
    id bigint NOT NULL,
    course_item_id bigint NOT NULL,
    scheduled_time timestamp without time zone,
    taken_at timestamp without time zone,
    status medication_reminder.log_status_enum,
    note_th text
);


ALTER TABLE medication_reminder.medication_logs OWNER TO postgres;

--
-- Name: medication_logs_id_seq; Type: SEQUENCE; Schema: medication_reminder; Owner: postgres
--

CREATE SEQUENCE medication_reminder.medication_logs_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE medication_reminder.medication_logs_id_seq OWNER TO postgres;

--
-- Name: medication_logs_id_seq; Type: SEQUENCE OWNED BY; Schema: medication_reminder; Owner: postgres
--

ALTER SEQUENCE medication_reminder.medication_logs_id_seq OWNED BY medication_reminder.medication_logs.id;


--
-- Name: medications; Type: TABLE; Schema: medication_reminder; Owner: postgres
--

CREATE TABLE medication_reminder.medications (
    id bigint NOT NULL,
    name_th text NOT NULL,
    dosage_form text,
    unit text,
    strength text,
    route text,
    image_url text,
    blister_front_url text,
    blister_back_url text,
    note_th text,
    created_at timestamp without time zone DEFAULT now(),
    dosage_form_id integer,
    unit_id integer
);


ALTER TABLE medication_reminder.medications OWNER TO postgres;

--
-- Name: medications_id_seq; Type: SEQUENCE; Schema: medication_reminder; Owner: postgres
--

CREATE SEQUENCE medication_reminder.medications_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE medication_reminder.medications_id_seq OWNER TO postgres;

--
-- Name: medications_id_seq; Type: SEQUENCE OWNED BY; Schema: medication_reminder; Owner: postgres
--

ALTER SEQUENCE medication_reminder.medications_id_seq OWNED BY medication_reminder.medications.id;


--
-- Name: patients; Type: TABLE; Schema: medication_reminder; Owner: postgres
--

CREATE TABLE medication_reminder.patients (
    id bigint NOT NULL,
    full_name_th text NOT NULL,
    age integer,
    gender medication_reminder.gender_enum,
    created_at timestamp without time zone DEFAULT now()
);


ALTER TABLE medication_reminder.patients OWNER TO postgres;

--
-- Name: TABLE patients; Type: COMMENT; Schema: medication_reminder; Owner: postgres
--

COMMENT ON TABLE medication_reminder.patients IS 'ข้อมูลผู้ป่วย';


--
-- Name: patients_id_seq; Type: SEQUENCE; Schema: medication_reminder; Owner: postgres
--

CREATE SEQUENCE medication_reminder.patients_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE medication_reminder.patients_id_seq OWNER TO postgres;

--
-- Name: patients_id_seq; Type: SEQUENCE OWNED BY; Schema: medication_reminder; Owner: postgres
--

ALTER SEQUENCE medication_reminder.patients_id_seq OWNED BY medication_reminder.patients.id;


--
-- Name: units; Type: TABLE; Schema: medication_reminder; Owner: postgres
--

CREATE TABLE medication_reminder.units (
    id integer NOT NULL,
    code text NOT NULL,
    name_th text NOT NULL
);


ALTER TABLE medication_reminder.units OWNER TO postgres;

--
-- Name: TABLE units; Type: COMMENT; Schema: medication_reminder; Owner: postgres
--

COMMENT ON TABLE medication_reminder.units IS 'หน่วยของยา';


--
-- Name: units_id_seq; Type: SEQUENCE; Schema: medication_reminder; Owner: postgres
--

CREATE SEQUENCE medication_reminder.units_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE medication_reminder.units_id_seq OWNER TO postgres;

--
-- Name: units_id_seq; Type: SEQUENCE OWNED BY; Schema: medication_reminder; Owner: postgres
--

ALTER SEQUENCE medication_reminder.units_id_seq OWNED BY medication_reminder.units.id;


--
-- Name: administration_methods id; Type: DEFAULT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.administration_methods ALTER COLUMN id SET DEFAULT nextval('medication_reminder.administration_methods_id_seq'::regclass);


--
-- Name: course_items id; Type: DEFAULT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.course_items ALTER COLUMN id SET DEFAULT nextval('medication_reminder.course_items_id_seq'::regclass);


--
-- Name: dosage_forms id; Type: DEFAULT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.dosage_forms ALTER COLUMN id SET DEFAULT nextval('medication_reminder.dosage_forms_id_seq'::regclass);


--
-- Name: dose_schedules id; Type: DEFAULT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.dose_schedules ALTER COLUMN id SET DEFAULT nextval('medication_reminder.dose_schedules_id_seq'::regclass);


--
-- Name: frequency_presets id; Type: DEFAULT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.frequency_presets ALTER COLUMN id SET DEFAULT nextval('medication_reminder.frequency_presets_id_seq'::regclass);


--
-- Name: medication_courses id; Type: DEFAULT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.medication_courses ALTER COLUMN id SET DEFAULT nextval('medication_reminder.medication_courses_id_seq'::regclass);


--
-- Name: medication_logs id; Type: DEFAULT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.medication_logs ALTER COLUMN id SET DEFAULT nextval('medication_reminder.medication_logs_id_seq'::regclass);


--
-- Name: medications id; Type: DEFAULT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.medications ALTER COLUMN id SET DEFAULT nextval('medication_reminder.medications_id_seq'::regclass);


--
-- Name: patients id; Type: DEFAULT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.patients ALTER COLUMN id SET DEFAULT nextval('medication_reminder.patients_id_seq'::regclass);


--
-- Name: units id; Type: DEFAULT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.units ALTER COLUMN id SET DEFAULT nextval('medication_reminder.units_id_seq'::regclass);


--
-- Data for Name: administration_methods; Type: TABLE DATA; Schema: medication_reminder; Owner: postgres
--

COPY medication_reminder.administration_methods (id, code, name_th) FROM stdin;
1	oral	รับประทาน
2	topical	ทา
3	ophthalmic	หยอดตา
4	inhalation	พ่น
5	nasal	พ่นจมูก
\.


--
-- Data for Name: course_items; Type: TABLE DATA; Schema: medication_reminder; Owner: postgres
--

COPY medication_reminder.course_items (id, course_id, medication_id, dosing_type, dose_amount, interval_hours, prn_condition_th, quantity_dispensed, administration_method_th, instruction_th, created_at, administration_method_id) FROM stdin;
\.


--
-- Data for Name: dosage_forms; Type: TABLE DATA; Schema: medication_reminder; Owner: postgres
--

COPY medication_reminder.dosage_forms (id, code, name_th) FROM stdin;
1	tablet	ยาเม็ด
2	capsule	แคปซูล
3	syrup	ยาน้ำ
4	cream	ยาครีม
5	ointment	ยาขี้ผึ้ง
6	eye_drop	ยาหยอดตา
7	inhaler	ยาพ่น
\.


--
-- Data for Name: dose_schedules; Type: TABLE DATA; Schema: medication_reminder; Owner: postgres
--

COPY medication_reminder.dose_schedules (id, course_item_id, time_of_day, meal_type, created_at) FROM stdin;
\.


--
-- Data for Name: frequency_presets; Type: TABLE DATA; Schema: medication_reminder; Owner: postgres
--

COPY medication_reminder.frequency_presets (id, times_per_day, description_th) FROM stdin;
1	1	วันละ 1 ครั้ง
2	2	วันละ 2 ครั้ง
3	3	วันละ 3 ครั้ง
4	4	วันละ 4 ครั้ง
\.


--
-- Data for Name: medication_courses; Type: TABLE DATA; Schema: medication_reminder; Owner: postgres
--

COPY medication_reminder.medication_courses (id, patient_id, course_name_th, start_date, end_date, stop_condition_th, is_active, created_at) FROM stdin;
\.


--
-- Data for Name: medication_logs; Type: TABLE DATA; Schema: medication_reminder; Owner: postgres
--

COPY medication_reminder.medication_logs (id, course_item_id, scheduled_time, taken_at, status, note_th) FROM stdin;
\.


--
-- Data for Name: medications; Type: TABLE DATA; Schema: medication_reminder; Owner: postgres
--

COPY medication_reminder.medications (id, name_th, dosage_form, unit, strength, route, image_url, blister_front_url, blister_back_url, note_th, created_at, dosage_form_id, unit_id) FROM stdin;
\.


--
-- Data for Name: patients; Type: TABLE DATA; Schema: medication_reminder; Owner: postgres
--

COPY medication_reminder.patients (id, full_name_th, age, gender, created_at) FROM stdin;
\.


--
-- Data for Name: units; Type: TABLE DATA; Schema: medication_reminder; Owner: postgres
--

COPY medication_reminder.units (id, code, name_th) FROM stdin;
1	tablet	เม็ด
2	capsule	แคปซูล
3	ml	มิลลิลิตร
4	cc	ซีซี
5	tsp	ช้อนชา
6	tbsp	ช้อนโต๊ะ
7	drop	หยด
\.


--
-- Name: administration_methods_id_seq; Type: SEQUENCE SET; Schema: medication_reminder; Owner: postgres
--

SELECT pg_catalog.setval('medication_reminder.administration_methods_id_seq', 5, true);


--
-- Name: course_items_id_seq; Type: SEQUENCE SET; Schema: medication_reminder; Owner: postgres
--

SELECT pg_catalog.setval('medication_reminder.course_items_id_seq', 1, false);


--
-- Name: dosage_forms_id_seq; Type: SEQUENCE SET; Schema: medication_reminder; Owner: postgres
--

SELECT pg_catalog.setval('medication_reminder.dosage_forms_id_seq', 7, true);


--
-- Name: dose_schedules_id_seq; Type: SEQUENCE SET; Schema: medication_reminder; Owner: postgres
--

SELECT pg_catalog.setval('medication_reminder.dose_schedules_id_seq', 1, false);


--
-- Name: frequency_presets_id_seq; Type: SEQUENCE SET; Schema: medication_reminder; Owner: postgres
--

SELECT pg_catalog.setval('medication_reminder.frequency_presets_id_seq', 4, true);


--
-- Name: medication_courses_id_seq; Type: SEQUENCE SET; Schema: medication_reminder; Owner: postgres
--

SELECT pg_catalog.setval('medication_reminder.medication_courses_id_seq', 1, false);


--
-- Name: medication_logs_id_seq; Type: SEQUENCE SET; Schema: medication_reminder; Owner: postgres
--

SELECT pg_catalog.setval('medication_reminder.medication_logs_id_seq', 1, false);


--
-- Name: medications_id_seq; Type: SEQUENCE SET; Schema: medication_reminder; Owner: postgres
--

SELECT pg_catalog.setval('medication_reminder.medications_id_seq', 1, false);


--
-- Name: patients_id_seq; Type: SEQUENCE SET; Schema: medication_reminder; Owner: postgres
--

SELECT pg_catalog.setval('medication_reminder.patients_id_seq', 1, false);


--
-- Name: units_id_seq; Type: SEQUENCE SET; Schema: medication_reminder; Owner: postgres
--

SELECT pg_catalog.setval('medication_reminder.units_id_seq', 7, true);


--
-- Name: administration_methods administration_methods_code_key; Type: CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.administration_methods
    ADD CONSTRAINT administration_methods_code_key UNIQUE (code);


--
-- Name: administration_methods administration_methods_pkey; Type: CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.administration_methods
    ADD CONSTRAINT administration_methods_pkey PRIMARY KEY (id);


--
-- Name: course_items course_items_pkey; Type: CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.course_items
    ADD CONSTRAINT course_items_pkey PRIMARY KEY (id);


--
-- Name: dosage_forms dosage_forms_code_key; Type: CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.dosage_forms
    ADD CONSTRAINT dosage_forms_code_key UNIQUE (code);


--
-- Name: dosage_forms dosage_forms_pkey; Type: CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.dosage_forms
    ADD CONSTRAINT dosage_forms_pkey PRIMARY KEY (id);


--
-- Name: dose_schedules dose_schedules_pkey; Type: CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.dose_schedules
    ADD CONSTRAINT dose_schedules_pkey PRIMARY KEY (id);


--
-- Name: frequency_presets frequency_presets_pkey; Type: CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.frequency_presets
    ADD CONSTRAINT frequency_presets_pkey PRIMARY KEY (id);


--
-- Name: medication_courses medication_courses_pkey; Type: CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.medication_courses
    ADD CONSTRAINT medication_courses_pkey PRIMARY KEY (id);


--
-- Name: medication_logs medication_logs_pkey; Type: CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.medication_logs
    ADD CONSTRAINT medication_logs_pkey PRIMARY KEY (id);


--
-- Name: medications medications_pkey; Type: CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.medications
    ADD CONSTRAINT medications_pkey PRIMARY KEY (id);


--
-- Name: patients patients_pkey; Type: CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.patients
    ADD CONSTRAINT patients_pkey PRIMARY KEY (id);


--
-- Name: units units_code_key; Type: CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.units
    ADD CONSTRAINT units_code_key UNIQUE (code);


--
-- Name: units units_pkey; Type: CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.units
    ADD CONSTRAINT units_pkey PRIMARY KEY (id);


--
-- Name: idx_course; Type: INDEX; Schema: medication_reminder; Owner: postgres
--

CREATE INDEX idx_course ON medication_reminder.course_items USING btree (course_id);


--
-- Name: idx_logs_time; Type: INDEX; Schema: medication_reminder; Owner: postgres
--

CREATE INDEX idx_logs_time ON medication_reminder.medication_logs USING btree (scheduled_time);


--
-- Name: idx_patient; Type: INDEX; Schema: medication_reminder; Owner: postgres
--

CREATE INDEX idx_patient ON medication_reminder.medication_courses USING btree (patient_id);


--
-- Name: idx_schedule_time; Type: INDEX; Schema: medication_reminder; Owner: postgres
--

CREATE INDEX idx_schedule_time ON medication_reminder.dose_schedules USING btree (time_of_day);


--
-- Name: course_items course_items_administration_method_id_fkey; Type: FK CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.course_items
    ADD CONSTRAINT course_items_administration_method_id_fkey FOREIGN KEY (administration_method_id) REFERENCES medication_reminder.administration_methods(id);


--
-- Name: course_items course_items_course_id_fkey; Type: FK CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.course_items
    ADD CONSTRAINT course_items_course_id_fkey FOREIGN KEY (course_id) REFERENCES medication_reminder.medication_courses(id) ON DELETE CASCADE;


--
-- Name: course_items course_items_medication_id_fkey; Type: FK CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.course_items
    ADD CONSTRAINT course_items_medication_id_fkey FOREIGN KEY (medication_id) REFERENCES medication_reminder.medications(id);


--
-- Name: dose_schedules dose_schedules_course_item_id_fkey; Type: FK CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.dose_schedules
    ADD CONSTRAINT dose_schedules_course_item_id_fkey FOREIGN KEY (course_item_id) REFERENCES medication_reminder.course_items(id) ON DELETE CASCADE;


--
-- Name: medication_courses medication_courses_patient_id_fkey; Type: FK CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.medication_courses
    ADD CONSTRAINT medication_courses_patient_id_fkey FOREIGN KEY (patient_id) REFERENCES medication_reminder.patients(id) ON DELETE CASCADE;


--
-- Name: medication_logs medication_logs_course_item_id_fkey; Type: FK CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.medication_logs
    ADD CONSTRAINT medication_logs_course_item_id_fkey FOREIGN KEY (course_item_id) REFERENCES medication_reminder.course_items(id) ON DELETE CASCADE;


--
-- Name: medications medications_dosage_form_id_fkey; Type: FK CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.medications
    ADD CONSTRAINT medications_dosage_form_id_fkey FOREIGN KEY (dosage_form_id) REFERENCES medication_reminder.dosage_forms(id);


--
-- Name: medications medications_unit_id_fkey; Type: FK CONSTRAINT; Schema: medication_reminder; Owner: postgres
--

ALTER TABLE ONLY medication_reminder.medications
    ADD CONSTRAINT medications_unit_id_fkey FOREIGN KEY (unit_id) REFERENCES medication_reminder.units(id);


--
-- PostgreSQL database dump complete
--

\unrestrict 2spLMBOgjMxo200GqCa8KNC6odjwiM5uNEjdfZ0iNKVZSYrPXovTfGdtlmxWWFw

