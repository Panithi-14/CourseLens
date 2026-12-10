
-- 1. Curriculum and registration matching summary

SELECT
    CASE
        WHEN cc.course_code IS NOT NULL
            AND r.course_code IS NOT NULL
            THEN 'matched'

        WHEN cc.course_code IS NOT NULL
            THEN 'curriculum_only'

        ELSE 'registration_only'
    END AS match_status,

    COUNT(*) AS total_courses

FROM courses AS c

LEFT JOIN curriculum_courses AS cc
    ON c.course_code = cc.course_code
    AND cc.curriculum_year = 2564

LEFT JOIN (
    SELECT DISTINCT course_code
    FROM registration_records
    WHERE academic_year = 2569
        AND semester = 2
) AS r
    ON c.course_code = r.course_code

WHERE cc.course_code IS NOT NULL
    OR r.course_code IS NOT NULL

GROUP BY match_status
ORDER BY match_status;


-- 2. Repeated teaching IDs

SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT teach_table_id) AS unique_teaching_ids,
    COUNT(*) - COUNT(DISTINCT teach_table_id)
        AS repeated_occurrences

FROM registration_records

WHERE academic_year = 2569
    AND semester = 2;


-- 3. Check whether repeated IDs have different details

WITH teaching_variants AS (
    SELECT DISTINCT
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

    FROM registration_records

    WHERE academic_year = 2569
        AND semester = 2
)

SELECT
    teach_table_id,
    COUNT(*) AS distinct_variants

FROM teaching_variants

GROUP BY teach_table_id

HAVING COUNT(*) > 1

ORDER BY teach_table_id;


-- 4. Inspect teaching days and time completeness

SELECT
    teach_day,
    COUNT(*) AS total_records,

    COUNT(*) FILTER (
        WHERE start_time IS NULL
            OR end_time IS NULL
    ) AS missing_time,

    COUNT(*) FILTER (
        WHERE end_time <= start_time
    ) AS invalid_time_range

FROM registration_records

WHERE academic_year = 2569
    AND semester = 2

GROUP BY teach_day

ORDER BY teach_day;


-- 5. Find matched elective courses

SELECT
    cc.course_code,
    cc.course_name_en,
    cc.category,
    cc.credits,
    cc.source_page,

    COUNT(DISTINCT r.teach_table_id)
        AS unique_teaching_ids

FROM curriculum_courses AS cc

INNER JOIN registration_records AS r
    ON cc.course_code = r.course_code
    AND r.academic_year = 2569
    AND r.semester = 2

WHERE cc.curriculum_year = 2564

GROUP BY
    cc.course_code,
    cc.course_name_en,
    cc.category,
    cc.credits,
    cc.source_page

ORDER BY cc.course_code;
