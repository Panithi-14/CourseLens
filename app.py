
import re
from datetime import time

import streamlit as st

from src.queries import search_courses


st.set_page_config(
    page_title="CourseLens",
    page_icon="book",
    layout="wide"
)

st.title("CourseLens")

st.caption(
    "Curriculum-aware Course Discovery & Data Traceability"
)

st.write(
    "KMITL Computer Engineering | Curriculum 2564 | "
    "Semester 2/2569"
)

st.info(
    "This application uses a registration snapshot and "
    "46 extracted elective courses. Results do not "
    "confirm enrollment eligibility or seat availability."
)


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

    day_labels = {
        "All": "Any day",
        "1": "Day 1",
        "2": "Monday (Day 2)",
        "3": "Day 3",
        "4": "Day 4",
        "5": "Day 5",
        "6": "Day 6",
        "7": "Day 7"
    }

    day = st.selectbox(
        "Teaching day",
        list(day_labels),
        format_func=lambda value: day_labels[value]
    )

    use_time_filter = st.checkbox(
        "Filter by available time"
    )

    col3, col4 = st.columns(2)

    with col3:
        available_from = st.time_input(
            "Available from",
            value=time(9, 0)
        )

    with col4:
        available_until = st.time_input(
            "Available until",
            value=time(17, 0)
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
    st.warning(
        "Not found under current filters: "
        + ", ".join(missing_from_results)
    )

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

st.caption(
    "Day codes are preserved from the source API. "
    "Only Monday (Day 2) has been verified so far."
)

st.caption(
    "CourseLens does not validate prerequisites, "
    "course equivalencies or lecture/lab pairing."
)
