# Mobile Learning — 12 December 2026

Read the exported source ZIP in ChatGPT. Learn in independent short sessions; no laptop required. Start a session with its number. Ask the tutor to quote the actual source before explaining, use small examples, ask one question at a time, and record what was understood and what needs review. No editing or executing code until 13 December.

| Lesson | Minutes | Source / focus | Check yourself |
|---|---:|---|---|
| 1 | 15 | README, architecture, file tree | Trace one course from PDF to browser. |
| 2 | 20 | extract_registration.py, profile_registration.py | Why preserve raw JSON? Why 131 records but 93 IDs? |
| 3 | 20 | extract_curriculum.py | Explain state-based parsing, PUA mapping and validation. |
| 4 | 20 | schema.sql, ERD | Explain PK, FK, composite key and why the registry has 90 codes. |
| 5 | 15 | compose.yaml, db.py | Image, container, volume, port, env and connection. |
| 6 | 25 | load_data.py | Explain flattening, set operations, parameterized INSERT and rollback. |
| 7 | 25 | queries.py | Explain LEFT JOIN, GROUP BY, CTE, COALESCE and time containment. |
| 8 | 20 | quality_checks.sql | Explain 17/29/44, repeated IDs vs conflicting details, lineage. |
| 9 | 15 | tests/test_queries.py | Explain automated vs manual tests and snapshot-specific expectations. |
| 10 | 15 | app.py, day_mapping.py | Trace one input to SQL and a result; explain limitations. |
| 11 | 20 | README, release notes | Write honest resume bullets and portfolio problem/solution/results. |
| 12 | 15 | all files | Explain CourseLens in 60 seconds and answer 3 questions in your own words. |

Total: 225 minutes (3h 45m), not a mandatory one-day quota. Priority if time is scarce: 1, 4, 6, 7, 8, 11, 12 (140 minutes). Each session ends with: understood / unclear / revisit on Dec 13. Do not pretend to understand code you have not reviewed.

## December 13 computer practice

1. Write a simple LEFT JOIN yourself and verify the counts.
2. Add a test for a boundary condition or unknown code; run the tests.
3. Modify one small query/UI label, inspect the diff, and revert or commit intentionally.
4. Finish resume and portfolio using only verified metrics and authorized screenshots.
