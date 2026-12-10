
CREATE TABLE IF NOT EXISTS courses (
    course_code TEXT PRIMARY KEY
);


CREATE TABLE IF NOT EXISTS curriculum_courses (
    curriculum_year INTEGER NOT NULL,

    course_code TEXT NOT NULL
        REFERENCES courses(course_code),

    course_name_th TEXT NOT NULL,
    course_name_en TEXT NOT NULL,

    credits INTEGER NOT NULL,
    lecture_hours INTEGER,
    lab_hours INTEGER,
    self_study_hours INTEGER,
    credit_raw TEXT,

    category TEXT NOT NULL,
    course_group TEXT,

    source_file TEXT NOT NULL,
    source_page INTEGER NOT NULL,
    printed_page INTEGER,

    PRIMARY KEY (curriculum_year, course_code)
);


CREATE TABLE IF NOT EXISTS registration_records (
    record_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    course_code TEXT NOT NULL
        REFERENCES courses(course_code),

    teach_table_id TEXT NOT NULL,

    course_name_th TEXT,
    course_name_en TEXT,
    credits INTEGER,

    academic_year INTEGER NOT NULL,
    semester INTEGER NOT NULL,

    section TEXT,
    sec_pair TEXT,
    lect_or_prac TEXT,

    teach_day TEXT,
    start_time TIME,
    end_time TIME,
    room_name TEXT,

    curriculum_id TEXT,
    class_year TEXT,
    subject_group TEXT,

    source_file TEXT NOT NULL,
    root_index INTEGER NOT NULL,
    group_index INTEGER NOT NULL,
    record_index INTEGER NOT NULL,

    UNIQUE (
        academic_year,
        semester,
        root_index,
        group_index,
        record_index
    )
);


CREATE INDEX IF NOT EXISTS idx_registration_course_code
    ON registration_records(course_code);
