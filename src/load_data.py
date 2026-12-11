import json
from pathlib import Path
from db import get_connection

PROJECT_ROOT = Path(__file__).resolve().parent.parent

CURRICULUM_PATH = (
    PROJECT_ROOT / "data" / "processed" / "curriculum_courses.json"
)

REGISTRATION_PATH = (
    PROJECT_ROOT / "data" / "raw" / "registration_2569_2.json"
)

CURRICULUM_YEAR = 2564
ACADEMIC_YEAR = 2569
SEMESTER = 2


def read_json(path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def flatten_registration(data):
    rows = []

    for root_index, root in enumerate(data):

        for group_index, group in enumerate(root["teachtable"]):

            for record_index, record in enumerate(group["data"]):

                row = {
                    "course_code": record["subject_id"],
                    "teach_table_id": record["teach_table_id"],

                    "course_name_th": record.get("subject_name_th"),
                    "course_name_en": record.get("subject_name_en"),
                    "credits": record.get("credit"),

                    "academic_year": ACADEMIC_YEAR,
                    "semester": SEMESTER,

                    "section": record.get("section"),
                    "sec_pair": record.get("sec_pair"),
                    "lect_or_prac": record.get("lect_or_prac"),

                    "teach_day": record.get("teach_day"),
                    "start_time": record.get("teach_time"),
                    "end_time": record.get("teach_time2"),
                    "room_name": record.get("room_name"),

                    "curriculum_id": root.get("curriculum2_id"),
                    "class_year": root.get("class"),
                    "subject_group": group.get("subject_type_name_en"),

                    "source_file": REGISTRATION_PATH.name,
                    "root_index": root_index,
                    "group_index": group_index,
                    "record_index": record_index
                }

                rows.append(row)

    return rows


def load_to_database(curriculum, registration_rows, all_codes, *, curriculum_source_file="ce_con_c2564edit1.pdf"):

    # Prepare curriculum rows
    curriculum_rows = []

    for course in curriculum:
        row = {
            **course,
            "curriculum_year": CURRICULUM_YEAR,
            "source_file": curriculum_source_file
        }

        curriculum_rows.append(row)

    # Prepare registration data types
    for row in registration_rows:

        for field in ["credits", "start_time", "end_time"]:
            if row[field] in (None, "", "-"):
                row[field] = None

        if row["credits"] is not None:
            row["credits"] = int(row["credits"])

    # Begin database transaction
    with get_connection() as conn:
        with conn.cursor() as cur:

            # 1. Remove previous data for the target scope
            cur.execute(
                """
                DELETE FROM curriculum_courses
                WHERE curriculum_year = %s
                """,
                (CURRICULUM_YEAR,)
            )

            cur.execute(
                """
                DELETE FROM registration_records
                WHERE academic_year = %s
                  AND semester = %s
                """,
                (ACADEMIC_YEAR, SEMESTER)
            )

            # 2. Insert master course codes
            cur.executemany(
                """
                INSERT INTO courses (course_code)
                VALUES (%s)
                ON CONFLICT (course_code) DO NOTHING
                """,
                [(code,) for code in sorted(all_codes)]
            )

            # 3. Insert curriculum courses
            cur.executemany(
                """
                INSERT INTO curriculum_courses (
                    curriculum_year,
                    course_code,
                    course_name_th,
                    course_name_en,
                    credits,
                    lecture_hours,
                    lab_hours,
                    self_study_hours,
                    credit_raw,
                    category,
                    course_group,
                    source_file,
                    source_page,
                    printed_page
                )
                VALUES (
                    %(curriculum_year)s,
                    %(course_code)s,
                    %(course_name_th)s,
                    %(course_name_en)s,
                    %(credits)s,
                    %(lecture_hours)s,
                    %(lab_hours)s,
                    %(self_study_hours)s,
                    %(credit_raw)s,
                    %(category)s,
                    %(course_group)s,
                    %(source_file)s,
                    %(source_page)s,
                    %(printed_page)s
                )
                """,
                curriculum_rows
            )

            # 4. Insert registration records
            cur.executemany(
                """
                INSERT INTO registration_records (
                    course_code,
                    teach_table_id,
                    course_name_th,
                    course_name_en,
                    credits,
                    academic_year,
                    semester,
                    section,
                    sec_pair,
                    lect_or_prac,
                    teach_day,
                    start_time,
                    end_time,
                    room_name,
                    curriculum_id,
                    class_year,
                    subject_group,
                    source_file,
                    root_index,
                    group_index,
                    record_index
                )
                VALUES (
                    %(course_code)s,
                    %(teach_table_id)s,
                    %(course_name_th)s,
                    %(course_name_en)s,
                    %(credits)s,
                    %(academic_year)s,
                    %(semester)s,
                    %(section)s,
                    %(sec_pair)s,
                    %(lect_or_prac)s,
                    %(teach_day)s,
                    %(start_time)s,
                    %(end_time)s,
                    %(room_name)s,
                    %(curriculum_id)s,
                    %(class_year)s,
                    %(subject_group)s,
                    %(source_file)s,
                    %(root_index)s,
                    %(group_index)s,
                    %(record_index)s
                )
                """,
                registration_rows
            )

            # 5. Remove unused master course codes
            cur.execute(
                """
                DELETE FROM courses AS c
                WHERE NOT EXISTS (
                    SELECT 1
                    FROM curriculum_courses AS cc
                    WHERE cc.course_code = c.course_code
                )
                AND NOT EXISTS (
                    SELECT 1
                    FROM registration_records AS r
                    WHERE r.course_code = c.course_code
                )
                """
            )

    print("\nDatabase loading completed successfully.")


def main():

    curriculum = read_json(CURRICULUM_PATH)
    registration = read_json(REGISTRATION_PATH)

    registration_rows = flatten_registration(registration)

    print("Curriculum courses:", len(curriculum))
    print("Registration rows:", len(registration_rows))

    print("\nSample registration row:")
    print(registration_rows[0])

    curriculum_codes = set()
    for course in curriculum:
        curriculum_codes.add(course["course_code"])

    registration_codes = set()
    for row in registration_rows:
        registration_codes.add(row["course_code"])

    all_codes = curriculum_codes | registration_codes
    matched_codes = curriculum_codes & registration_codes
    curriculum_only = curriculum_codes - registration_codes
    registration_only = registration_codes - curriculum_codes

    print("Curriculum codes:", len(curriculum_codes))
    print("Registration codes:", len(registration_codes))
    print("All codes:", len(all_codes))
    print("Matched codes:", len(matched_codes))
    print("Curriculum only:", len(curriculum_only))
    print("Registration only:", len(registration_only))
    print("Matched course list:", sorted(matched_codes))

    load_to_database(
    curriculum,
    registration_rows,
    all_codes
    )

if __name__ == "__main__":
    main()
