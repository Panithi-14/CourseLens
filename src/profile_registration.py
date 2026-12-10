import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_PATH = (
    PROJECT_ROOT / "data" / "raw" / "registration_2569_2.json"
)

with INPUT_PATH.open("r", encoding="utf-8") as file:
    data = json.load(file)

print("Number of root objects:", len(data))

total_records = 0
subject_ids = set()
teaching_table_ids = set()

for index, item in enumerate(data):
    print('Object', index)
    print('Class:', item["class"])
    print('Curriculum ID:', item["curriculum2_id"])
    print('Curriculum Name:', item["curriculum_name_en"])
    print('Department Name:', item["department_name_en"])
    print('Number of subject groups:', len(item["teachtable"]))

    for group in item["teachtable"]:
        print('  Subject group:', group["subject_type_name_en"])
        print('  Number of Teaching Records:', len(group["data"]))
        print()

        for record in group["data"]:
            total_records += 1
            subject_ids.add(record["subject_id"])
            teaching_table_ids.add(record["teach_table_id"])

print("Total records:", total_records)
print("Unique subjects:", len(subject_ids))
print("Unique teaching IDs:", len(teaching_table_ids))
print("Repeated ID occurrences:", total_records - len(teaching_table_ids))
