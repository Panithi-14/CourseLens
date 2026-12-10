
import unittest
from datetime import time

from src.queries import search_courses


class TestCourseQueries(unittest.TestCase):

    def test_default_electives(self):
        rows = search_courses()

        unique_codes = {
            row["course_code"] for row in rows
        }

        self.assertEqual(len(unique_codes), 46)


    def test_matched_electives(self):
        rows = search_courses(matched_only=True)

        unique_codes = {
            row["course_code"] for row in rows
        }

        self.assertEqual(len(unique_codes), 17)
        self.assertEqual(len(rows), 18)

        for row in rows:
            self.assertEqual(row["match_status"], "Matched")


    def test_multiple_course_codes(self):
        codes = ["01076533", "01076582"]

        rows = search_courses(course_codes=codes)

        result_codes = {
            row["course_code"] for row in rows
        }

        self.assertEqual(result_codes, set(codes))


    def test_curriculum_only(self):
        rows = search_courses(
            course_codes=["01076589"]
        )

        self.assertEqual(len(rows), 1)

        row = rows[0]

        self.assertEqual(
            row["match_status"],
            "Curriculum only"
        )

        self.assertIsNone(row["teach_table_id"])
        self.assertIsNone(row["start_time"])


    def test_all_known_courses(self):
        rows = search_courses(electives_only=False)

        unique_codes = {
            row["course_code"] for row in rows
        }

        teaching_ids = [
            row["teach_table_id"]
            for row in rows
            if row["teach_table_id"] is not None
        ]

        self.assertEqual(len(unique_codes), 90)
        self.assertEqual(len(teaching_ids), 93)

        self.assertEqual(
            len(teaching_ids),
            len(set(teaching_ids))
        )


    def test_schedule_filter(self):
        available_from = time(9, 0)
        available_until = time(12, 0)

        rows = search_courses(
            teach_day="2",
            start_time=available_from,
            end_time=available_until
        )

        self.assertEqual(len(rows), 2)

        for row in rows:

            actual_start = time.fromisoformat(
                row["start_time"]
            )

            actual_end = time.fromisoformat(
                row["end_time"]
            )

            self.assertEqual(row["teach_day"], "2")

            self.assertGreaterEqual(
                actual_start, available_from
            )

            self.assertLessEqual(
                actual_end, available_until
            )


    def test_source_traceability(self):
        rows = search_courses(matched_only=True)

        for row in rows:

            self.assertEqual(
                row["curriculum_year"], 2564
            )

            self.assertIn(
                row["source_page"],
                range(21, 26)
            )

            self.assertTrue(row["curriculum_source"])
            self.assertTrue(row["registration_sources"])

            self.assertGreaterEqual(
                row["source_occurrences"], 1
            )


    def test_source_occurrences_preserved(self):
        rows = search_courses(electives_only=False)

        total_occurrences = sum(
            row["source_occurrences"] or 0
            for row in rows
        )

        self.assertEqual(total_occurrences, 131)


if __name__ == "__main__":
    unittest.main()
