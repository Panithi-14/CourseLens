# Teaching-day mapping evidence

Baseline: code `2` = Monday, previously compared with the timetable. Other codes remain unverified; the common Sunday=1 convention is a hypothesis, not a verified result. Code 7 was not observed in the baseline snapshot.

Run `python tools/check_day_mapping.py` to get one representative course/section/time per observed day from the existing local JSON. Compare against the official timetable already available to you, matching term, code, section and time. Do not make additional API requests merely to infer the mapping. Record the date and evidence; add confirmed codes to `src/day_mapping.py` only. If a course has several meetings, match the specific teaching time and record.

| Code | Named day | Evidence status |
|---|---|---|
| 1 | — | Pending |
| 2 | Monday | Prior manual comparison |
| 3 | — | Pending |
| 4 | — | Pending |
| 5 | — | Pending |
| 6 | — | Pending |
| 7 | — | Not observed; unverified |

Do not copy personal information or official timetable screenshots into the public repository.
