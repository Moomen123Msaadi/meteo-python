# Human-readable dates, independent of the server locale.

from datetime import date, datetime

MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

FORMATS = ["%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d", "%d-%m-%Y", "%d.%m.%Y"]


def parse_date(value):
    # accept a date object or a text date, return None when unusable
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value

    text = str(value).strip()[:10]
    for fmt in FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def long_date(value):
    # "Tuesday 31 December 2024"
    d = parse_date(value)
    if d is None:
        return "Date unavailable"
    return DAYS[d.weekday()] + " " + str(d.day) + " " + MONTHS[d.month - 1] + " " + str(d.year)


def short_date(value):
    # "31 Dec 2024"
    d = parse_date(value)
    if d is None:
        return "—"
    return str(d.day) + " " + MONTHS[d.month - 1][:3] + " " + str(d.year)


def weekday_short(value):
    # "Tue"
    d = parse_date(value)
    if d is None:
        return "—"
    return DAYS[d.weekday()][:3]