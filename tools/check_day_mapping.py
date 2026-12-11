"""Read the local snapshot only; print one timetable lookup example per day."""
import json
from pathlib import Path

root = Path(__file__).resolve().parent.parent
with (root / 'data/raw/registration_2569_2.json').open(encoding='utf-8') as f:
    data = json.load(f)
seen = set()
for entry in data:
    for group in entry['teachtable']:
        for record in group['data']:
            day = record.get('teach_day')
            if day in seen:
                continue
            seen.add(day)
            print('day=', day, 'code=', record.get('subject_id'),
                  'section=', record.get('section'),
                  'time=', record.get('teach_time'), record.get('teach_time2'),
                  'teaching_id=', record.get('teach_table_id'))
