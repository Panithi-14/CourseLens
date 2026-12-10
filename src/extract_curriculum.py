
import json
import re
import pymupdf
from pathlib import Path
from collections import Counter

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_PATH = (
    PROJECT_ROOT / "data" / "raw" / "ce_con_c2564edit1.pdf"
)

OUTPUT_PATH = (
    PROJECT_ROOT / "data" / "processed" / "curriculum_courses.json"
)

PDF_PAGES = range(21, 26)

CODE_PATTERN = re.compile(
    r"^([0-9]{8})(?:\s+(.*))?$"
)

CREDIT_PATTERN = re.compile(
    r"([0-9]+)\s*\(([0-9]+)-([0-9]+)-([0-9]+)\)"
)

THAI_MAP = str.maketrans({
    "\uf701": "ิ",
    "\uf70a": "่",
    "\uf70b": "้",
    "\uf70c": "๊",
    "\uf70d": "๋",
    "\uf70e": "์",
    "\uf710": "ั",
})

courses = []

category = None
group = None

with pymupdf.open(INPUT_PATH) as doc:
    print("Total pages:", len(doc))

    for page_number in PDF_PAGES:
        text = doc[page_number - 1].get_text()

        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ]

        printed_page = next(
            int(line)
            for line in lines[:4]
            if re.fullmatch(r"[0-9]{1,2}", line)
        )

        before_count = len(courses)
        i = 0

        while i < len(lines):
            line = lines[i]
            i += 1

            # Identify curriculum category
            if line.startswith("ข.2.3"):
                category = "compulsory_elective"
                group = None

            elif line.startswith("ข.3 "):
                category = None
                group = None

            elif line.startswith("ข.4 "):
                category = "major_elective"
                group = None

            # Ignore courses outside the target categories
            if category is None:
                continue

            # Identify course group
            if line.startswith(("1) ", "2) ", "3) ", "กลุ")):
                group = line.translate(THAI_MAP)

            # Find course code
            match = CODE_PATTERN.fullmatch(line)

            if not match:
                continue

            course_code = match.group(1)

            # Thai name may appear on the same line as the code
            name_and_credit = match.group(2) or ""

            # Read until credit information is found
            while not CREDIT_PATTERN.search(name_and_credit):

                if i >= len(lines) or CODE_PATTERN.fullmatch(lines[i]):
                    raise ValueError(
                        f"Missing credits: {course_code}"
                    )

                name_and_credit += " " + lines[i]
                i += 1

            # Separate Thai name and credit information
            credit = CREDIT_PATTERN.search(name_and_credit)

            course_name_th = (
                name_and_credit[:credit.start()].strip()
            )

            # Validate course structure
            if (
                not course_name_th
                or name_and_credit[credit.end():].strip()
                or i >= len(lines)
                or CODE_PATTERN.fullmatch(lines[i])
            ):
                raise ValueError(
                    f"Invalid course record: {course_code}"
                )

            course_name_en = lines[i]
            i += 1

            course = {
                "course_code": course_code,
                "course_name_th": course_name_th.translate(THAI_MAP),
                "course_name_en": course_name_en,
                "credit_raw": credit.group(0),
                "credits": int(credit.group(1)),
                "lecture_hours": int(credit.group(2)),
                "lab_hours": int(credit.group(3)),
                "self_study_hours": int(credit.group(4)),
                "category": category,
                "course_group": group,
                "source_page": page_number,
                "printed_page": printed_page,
            }

            courses.append(course)

        print(
            f"PDF page {page_number} "
            f"(printed page {printed_page}): "
            f"{len(courses) - before_count} courses"
        )

# Data validation
category_counts = Counter(
    course["category"] for course in courses
)

unique_codes = {
    course["course_code"] for course in courses
}

print()
print("Total courses:", len(courses))
print("Unique course codes:", len(unique_codes))

for category, count in category_counts.items():
    print(f"{category}: {count}")

if len(courses) != len(unique_codes):
    raise ValueError("Duplicate course codes found")

if category_counts != {
    "compulsory_elective": 8,
    "major_elective": 38,
}:
    raise ValueError("Unexpected course counts")

# Check for remaining private-use Unicode characters
remaining_pua = {
    char
    for course in courses
    for value in course.values()
    if isinstance(value, str)
    for char in value
    if 0xE000 <= ord(char) <= 0xF8FF
}

print("Remaining PUA characters:", len(remaining_pua))

if remaining_pua:
    raise ValueError(
        f"Unmapped characters: {remaining_pua!r}"
    )

# Save structured JSON
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT_PATH.open("w", encoding="utf-8") as file:
    json.dump(
        courses,
        file,
        ensure_ascii=False,
        indent=2
    )

print("Saved to:", OUTPUT_PATH)
