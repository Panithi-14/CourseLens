"""Load fictional fixtures into an isolated demo database. Never replace real data."""
import os
from pathlib import Path
from db import get_connection
from load_data import read_json, flatten_registration, load_to_database

ROOT = Path(__file__).resolve().parent.parent
if os.environ.get('POSTGRES_DB') != 'courselens_demo':
    raise SystemExit('Set POSTGRES_DB=courselens_demo before running.')

with get_connection() as conn:
    name = conn.execute('SELECT current_database()').fetchone()[0]
    if name != 'courselens_demo':
        raise RuntimeError('Wrong database; stopped')
    conn.execute((ROOT / 'sql/schema.sql').read_text(encoding='utf-8-sig'))

curriculum = read_json(ROOT / 'demo/curriculum.json')
registration = flatten_registration(read_json(ROOT / 'demo/registration.json'))
for row in registration:
    row['source_file'] = 'demo/registration.json'
codes = {r['course_code'] for r in curriculum + registration}
load_to_database(curriculum, registration, codes,
                 curriculum_source_file='demo/curriculum.json (synthetic)')
with get_connection() as conn:
    for table, expected in [('courses', 5), ('curriculum_courses', 3), ('registration_records', 6)]:
        # Table names are fixed internal constants, never user input.
        actual = conn.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]
        if actual != expected:
            raise RuntimeError(f'{table}: expected {expected}, got {actual}')
        print(table, actual)
print('Synthetic demo seeded; no real database modified.')
