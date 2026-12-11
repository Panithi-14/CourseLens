# Release preparation — 11 December 2026

Baseline: `7ecccd6`, confirmed 10 December 2026 by local terminal output. Core MVP passed 8 manual and 8 automated snapshot-specific checks; extraction, loading, SQL quality checks, tests and Streamlit startup passed on rerun. Git working tree was clean then.

## Proposed release changes (AI-assisted)

- `app.py`: remove the separate enable-time checkbox. Two empty times mean no restriction; one missing bound or reversed/equal bounds gives validation feedback. Both valid times activate the existing SQL filter. Show active schedule filters and distinguish absent codes from known codes excluded by filters.
- `src/day_mapping.py`: centralize verified day labels; do not guess unconfirmed mappings.
- `src/load_data.py`: add a backward-compatible keyword argument for curriculum source name, enabling the same loader to label synthetic source correctly.
- `demo/` and `src/seed_demo.py`: fictional data in an isolated database, explicit banner, local-only launch instructions.
- Add English README, editable DOT diagrams and SVG renderings, day-evidence helper, source-only export helper, and mobile learning roadmap.

No SQL search semantics or production schema changes. No new product features.

## Verification record (fill after local run)

| Check | Result |
|---|---|
| Baseline tests (before release) | PASS, 8/8 on 10 Dec |
| Release patch application and syntax check | Pending local execution |
| Real snapshot integration tests after patch | Pending |
| Default search: 46 / 17 / 18 | Pending |
| Day 2, 09:00–12:00: 2 / 2 / 2 without a checkbox | Pending |
| One bound / equal or reversed times rejected | Pending |
| Unknown and filtered known code distinguished | Pending |
| Demo seed and app banner | Pending |
| Demo counts and time filter | Pending |
| Git diff / tracked files / history review | Pending |
| Source archive content review | Pending |
| Data redistribution permission | Not confirmed; do not distribute real data |

Record actual commands, results, date and failures here. Do not mark a check PASS unless executed successfully. Keep a copy of the baseline commit. The release kit itself was prepared without access to the student's working tree or PostgreSQL instance.
