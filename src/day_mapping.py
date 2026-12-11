# Add named days only after comparing a source record against the official timetable.
VERIFIED_DAYS = {"2": "Monday"}


def day_label(code):
    name = VERIFIED_DAYS.get(code)
    return f"{name} (Day {code})" if name else f"Day {code} (unverified)"
