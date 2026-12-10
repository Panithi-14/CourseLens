
from .db import get_connection
from psycopg.rows import dict_row


def search_courses(
    course_codes=None,
    electives_only=True,
    category=None,
    matched_only=False,
    teach_day=None,
    start_time=None,
    end_time=None
):

    query = """
        WITH teaching AS (
            SELECT
                teach_table_id,
                course_code,
                course_name_th,
                course_name_en,
                credits,
                section,
                sec_pair,
                lect_or_prac,
                teach_day,
                start_time,
                end_time,
                room_name,

                COUNT(*) AS source_occurrences,

                STRING_AGG(
                    CONCAT(
                        source_file,
                        ' : [', root_index,
                        '].teachtable[', group_index,
                        '].data[', record_index, ']',
                        ' | curriculum=', curriculum_id,
                        ' | class=', class_year,
                        ' | group=', subject_group
                    ),
                    '; '
                    ORDER BY root_index, group_index, record_index
                ) AS registration_sources

            FROM registration_records

            WHERE academic_year = 2569
                AND semester = 2

            GROUP BY
                teach_table_id,
                course_code,
                course_name_th,
                course_name_en,
                credits,
                section,
                sec_pair,
                lect_or_prac,
                teach_day,
                start_time,
                end_time,
                room_name
        )

        SELECT
            c.course_code,

            COALESCE(
                cc.course_name_th,
                t.course_name_th
            ) AS course_name_th,

            COALESCE(
                cc.course_name_en,
                t.course_name_en
            ) AS course_name_en,

            COALESCE(
                cc.credits,
                t.credits
            ) AS credits,

            cc.category,
            cc.course_group,

            CASE
                WHEN cc.course_code IS NOT NULL
                    AND t.teach_table_id IS NOT NULL
                    THEN 'Matched'

                WHEN cc.course_code IS NOT NULL
                    THEN 'Curriculum only'

                ELSE 'Registration only'
            END AS match_status,

            t.teach_table_id,
            t.section,
            t.sec_pair,
            t.lect_or_prac,
            t.teach_day,
            t.start_time::text AS start_time,
            t.end_time::text AS end_time,
            t.room_name,

            cc.course_name_en AS curriculum_name_en,
            t.course_name_en AS registration_name_en,
            cc.credits AS curriculum_credits,
            t.credits AS registration_credits,

            cc.curriculum_year,
            cc.source_file AS curriculum_source,
            cc.source_page,
            cc.printed_page,

            t.source_occurrences,
            t.registration_sources

        FROM courses AS c

        LEFT JOIN curriculum_courses AS cc
            ON c.course_code = cc.course_code
            AND cc.curriculum_year = 2564

        LEFT JOIN teaching AS t
            ON c.course_code = t.course_code

        WHERE (
            cc.course_code IS NOT NULL
            OR t.teach_table_id IS NOT NULL
        )
    """

    conditions = []
    params = {}

    if course_codes:
        conditions.append(
            "c.course_code = ANY(%(course_codes)s)"
        )
        params["course_codes"] = course_codes

    if electives_only:
        conditions.append(
            "cc.course_code IS NOT NULL"
        )

    if category:
        conditions.append(
            "cc.category = %(category)s"
        )
        params["category"] = category

    if matched_only:
        conditions.append(
            """
            cc.course_code IS NOT NULL
            AND t.teach_table_id IS NOT NULL
            """
        )

    if teach_day:
        conditions.append(
            "t.teach_day = %(teach_day)s"
        )
        params["teach_day"] = teach_day

    if start_time is not None:
        conditions.append(
            "t.start_time >= %(start_time)s"
        )
        params["start_time"] = start_time

    if end_time is not None:
        conditions.append(
            "t.end_time <= %(end_time)s"
        )
        params["end_time"] = end_time

    for condition in conditions:
        query += "\nAND (" + condition + ")"

    query += """
        ORDER BY
            c.course_code,
            t.section,
            t.teach_day,
            t.start_time,
            t.teach_table_id
    """

    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(query, params)
            return cur.fetchall()
