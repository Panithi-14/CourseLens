
import os
import re

import streamlit as st

from src.queries import search_courses
from src.day_mapping import day_label


st.set_page_config(
    page_title="CourseLens",
    page_icon="book",
    layout="wide"
)

st.title("CourseLens")

st.caption(
    "Curriculum-aware Course Discovery & Data Traceability"
)

if os.environ.get("POSTGRES_DB") == "courselens_demo":
    st.warning("SYNTHETIC DEMO — fictional courses, schedules and source references. Not university data.")
else:
    st.write("KMITL Computer Engineering | Curriculum 2564 | Semester 2/2569")
    st.info("Uses a selected registration snapshot and 46 extracted electives. Results do not confirm enrollment eligibility or seat availability.")


# Search filters

st.subheader("Search filters")

with st.form("search_form"):

    raw_codes = st.text_area(
        "Course codes",
        placeholder="01076533, 01076582",
        help="Separate codes with commas, spaces or new lines."
    )

    col1, col2 = st.columns(2)

    with col1:
        scope = st.selectbox(
            "Search scope",
            [
                "All extracted electives",
                "All known course codes"
            ]
        )

    with col2:
        category_label = st.selectbox(
            "Course category",
            [
                "All categories",
                "Compulsory elective",
                "Major elective"
            ]
        )

    matched_only = st.checkbox(
        "Show matched electives only"
    )

    st.markdown("**Schedule filters**")

    day_labels = {"All": "Any day"}
    day_labels.update({str(i): day_label(str(i)) for i in range(1, 8)})

    day = st.selectbox(
        "Teaching day",
        list(day_labels),
        format_func=lambda value: day_labels[value]
    )

    st.caption("Leave both times empty for no time filter, or select both to filter teaching records.")

    col3, col4 = st.columns(2)

    with col3:
        available_from = st.time_input(
            "Available from",
            value=None
        )

    with col4:
        available_until = st.time_input(
            "Available until",
            value=None
        )

    submitted = st.form_submit_button(
        "Search"
    )


# Input validation

course_codes = list(dict.fromkeys(
    code
    for code in re.split(r"[\s,;]+", raw_codes.strip())
    if code
))

invalid_codes = [
    code
    for code in course_codes
    if not re.fullmatch(r"[0-9]{8}", code)
]

if invalid_codes:
    st.error(
        "Invalid course codes: " + ", ".join(invalid_codes)
    )
    st.stop()

if (available_from is None) != (available_until is None):
    st.error("Select both available times, or leave both empty.")
    st.stop()

use_time_filter = available_from is not None and available_until is not None

if use_time_filter and available_from >= available_until:
    st.error(
        "Available from must be earlier than available until."
    )
    st.stop()


# Map UI options to query parameters

category_map = {
    "All categories": None,
    "Compulsory elective": "compulsory_elective",
    "Major elective": "major_elective"
}

category = category_map[category_label]

electives_only = (
    scope == "All extracted electives"
)

teach_day = None if day == "All" else day

start_time = (
    available_from if use_time_filter else None
)

end_time = (
    available_until if use_time_filter else None
)


# Query database

try:

    rows = search_courses(
        course_codes=course_codes,
        electives_only=electives_only,
        category=category,
        matched_only=matched_only,
        teach_day=teach_day,
        start_time=start_time,
        end_time=end_time
    )

except Exception as error:
    st.error(
        "Database query failed: "
        + type(error).__name__
    )
    st.stop()


# Search results

st.divider()
st.subheader("Search results")

unique_courses = {
    row["course_code"]
    for row in rows
}

matched_courses = {
    row["course_code"]
    for row in rows
    if row["match_status"] == "Matched"
}

teaching_rows = sum(
    1 for row in rows
    if row["teach_table_id"] is not None
)

m1, m2, m3 = st.columns(3)

m1.metric("Courses found", len(unique_courses))
m2.metric("Matched electives", len(matched_courses))
m3.metric("Teaching records", teaching_rows)

if teach_day or use_time_filter:
    st.caption("Active schedule filters: " + day_labels[day] + (f" | {available_from:%H:%M}–{available_until:%H:%M}" if use_time_filter else " | no time restriction"))
    st.caption(
        "Schedule filters return individual teaching records "
        "within the selected day or time range. "
        "Courses without a matching schedule are excluded."
    )

missing_from_results = [
    code
    for code in course_codes
    if code not in unique_courses
]

if missing_from_results:
    try:
        known_rows = search_courses(
            course_codes=missing_from_results,
            electives_only=False
        )
    except Exception as error:
        st.error("Could not check missing codes: " + type(error).__name__)
        st.stop()
    known = {row["course_code"] for row in known_rows}
    unknown = [code for code in missing_from_results if code not in known]
    excluded = [code for code in missing_from_results if code in known]
    if unknown:
        st.warning("Not present in loaded sources: " + ", ".join(unknown))
    if excluded:
        st.warning("Known codes excluded by current filters: " + ", ".join(excluded))

if not rows:
    st.warning("No results match the selected filters.")
    st.stop()


# Main result table

display_columns = [
    "course_code",
    "course_name_th",
    "course_name_en",
    "credits",
    "category",
    "match_status",
    "section",
    "sec_pair",
    "lect_or_prac",
    "teach_day",
    "start_time",
    "end_time",
    "room_name"
]

display_rows = [
    {
        column: row[column]
        for column in display_columns
    }
    for row in rows
]

st.dataframe(
    display_rows,
    hide_index=True
)


# Source traceability

st.subheader("Source traceability")

source_columns = [
    "course_code",
    "teach_table_id",
    "curriculum_year",
    "curriculum_source",
    "source_page",
    "printed_page",
    "source_occurrences",
    "registration_sources",
    "curriculum_name_en",
    "registration_name_en",
    "curriculum_credits",
    "registration_credits"
]

with st.expander("View source references"):

    source_rows = [
        {
            column: row[column]
            for column in source_columns
        }
        for row in rows
    ]

    st.dataframe(
        source_rows,
        hide_index=True
    )

st.caption("Day codes are preserved. Named days are shown only when verified; see docs/day_mapping.md.")

st.caption(
    "CourseLens does not validate prerequisites, "
    "course equivalencies or lecture/lab pairing."
)
