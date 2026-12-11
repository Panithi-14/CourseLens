# CourseLens

**Curriculum-aware Course Discovery & Data Traceability**

An individual educational data-engineering project that combines a curriculum document and a selected registration timetable snapshot. It helps students discover electives, search multiple course codes, and find individual teaching records within a free time window. It is not an official registration service.

## Architecture

![Data pipeline](docs/architecture.svg)

![Relational model](docs/erd.svg)

Python extracts and normalizes PDF text, flattens nested registration JSON, and matches exact course codes. PostgreSQL stores source-specific attributes and a shared code registry. SQL serves searches and groups repeated teaching details while retaining all source occurrences. Streamlit provides a local interface.

## Verified baseline (10 December 2026, commit `7ecccd6`)

| Metric | Result |
|---|---:|
| Extracted curriculum 2564 electives | 46 (8 compulsory, 38 major) |
| Registration snapshot records, term 2/2569 | 131 |
| Distinct registration course codes | 61 |
| Union of course codes | 90 |
| Exact code matches | 17 |
| Curriculum-only / registration-only codes | 29 / 44 |
| Distinct teaching IDs / repeated occurrences | 93 / 38 |
| Missing times / invalid time ranges | 0 / 0 |
| Conflicting repeated teaching details in checked fields | 0 |
| Manual checks / automated integration tests | 8/8 each |

These are historical results from the selected local snapshot, not live university-wide statistics. Repeat loading preserved row counts; the source pointers and occurrence totals were also checked. Identity IDs may change during replacement. Tests are snapshot-specific. See [release notes](docs/RELEASE_NOTES.md) for subsequent changes and verification status.

## Setup (Windows PowerShell)

Requirements: Python 3.13 (baseline environment), Git, Docker Desktop with Compose. From the repository root:

```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and choose a local password. Do not commit it. Do not overwrite an existing `.env` or change the password of an existing database volume without a migration plan.

```powershell
docker compose up -d
docker compose ps
```

Wait until the container is healthy. The host database port is 5433, bound to loopback. The next section is a safe demo that does not require original university data.

## Synthetic demo (recommended for sharing)

The `demo/` fixtures are entirely fictional; codes, names, rooms, contexts and source-page placeholders do not represent real courses. The application shows a synthetic-demo warning. The demo database is separate from the real database.

Create the demo database once (if it already exists, skip this command):

```powershell
docker compose exec db psql -U courselens -d courselens -c "CREATE DATABASE courselens_demo;"
```

Then load and open the demo:

```powershell
$env:POSTGRES_DB = 'courselens_demo'
python src\seed_demo.py
python -m streamlit run app.py --server.address 127.0.0.1
```

Expected demo counts: 5 master codes, 3 curriculum rows, 6 registration occurrences, 5 distinct teaching IDs. Default elective view: 3 courses, 2 matched electives, 3 teaching records. Day 2, 09:00–12:00: 2 teaching records. These expectations must be verified locally. Stop Streamlit with Ctrl+C and clear the override:

```powershell
Remove-Item Env:POSTGRES_DB
```

Do not run the real-snapshot tests against the synthetic demo database.

## Original local workflow (authorized inputs only)

The original PDF and API snapshot are excluded from version control. If you already have authorized local copies, put them at `data/raw/ce_con_c2564edit1.pdf` and `data/raw/registration_2569_2.json`. Access and redistribution permission must be checked separately. The API extraction script is retained for technical review; do not run it against a service without appropriate authorization.

```powershell
Get-Content sql\schema.sql -Raw | docker compose exec -T db psql -U courselens -d courselens -v ON_ERROR_STOP=1 --single-transaction
python src\extract_curriculum.py
python src\load_data.py
Get-Content sql\quality_checks.sql -Raw | docker compose exec -T db psql -U courselens -d courselens -v ON_ERROR_STOP=1
python -m unittest discover -s tests -v
python -m streamlit run app.py --server.address 127.0.0.1
```

If the snapshot differs, the parser assumptions and expected counts in the integration tests may require changes. Stop the app with Ctrl+C; `docker compose stop` preserves the database volume. Never use `down -v` unless intentionally deleting data.

## Repository layout

- `src/extract_registration.py`: API extraction.
- `src/profile_registration.py`: nested structure and repeated-ID profiling.
- `src/extract_curriculum.py`: selected-page parsing, Thai normalization and validation.
- `src/load_data.py`: flattening, exact matching, transaction-based snapshot replacement.
- `src/db.py`: environment-based PostgreSQL connection.
- `src/queries.py`: parameterized SQL searches and source aggregation.
- `src/day_mapping.py`: explicitly verified day labels.
- `app.py`: Streamlit search UI.
- `sql/`: schema and quality checks.
- `tests/`: snapshot-specific query integration tests.
- `demo/`, `src/seed_demo.py`: isolated synthetic demo.
- `tools/`: day evidence and source-only export helpers.

## Design decisions and limitations

- Course codes are strings to preserve leading zeros. The master table is a code registry, not a claim that same-code courses are equivalent.
- Curriculum year is separate from teaching academic year. Only selected 2564 electives were extracted; the 2569 curriculum is not ingested.
- Repeated teaching IDs are preserved in storage; grouped display rows retain all source positions. No conflicting variants were found in the fields checked on the baseline.
- A missing match is not an error or proof that a course is not offered. The selected registration scope is not the entire university.
- Schedule filters work on individual teaching records, not a guaranteed clash-free full course schedule. Prerequisites, section pairing, substitutions and eligibility are not validated.
- Only day labels with recorded evidence are named; other values remain source codes. See [day mapping](docs/day_mapping.md).
- PDF source-page values refer to physical PDF pages in the real dataset; the fictional demo uses explicitly synthetic placeholders instead.
- One snapshot per term, no historical refresh management, and no public deployment.
- AI assisted substantially with parser, schema, ingestion, query/UI and test implementation. The student implemented profiling and set matching and participated in modeling decisions and local verification.

## Data and publication

Official registration site: https://regis.reg.kmitl.ac.th/ (copyright notice and test-site notice observed 11 December 2026). No redistribution permission for the actual dataset or PDF has been confirmed. Keep originals, derived real datasets, real-data screenshots and credentials out of shared repositories and archives. Use only fictional fixtures and screenshots for public demonstrations. Contact the Registrar (enroll-reg@kmitl.ac.th) and the curriculum owner for permission. No third-party dataset license is asserted.
