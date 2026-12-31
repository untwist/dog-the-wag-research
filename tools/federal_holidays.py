"""U.S. federal holidays, worked out from the calendar and never from article counts.

The holidays are those in 5 U.S.C. 6103(a), on the day itself. When one falls on a weekend,
the weekday off in its place doesn't count. Inauguration Day is left out because it is a
holiday only around Washington.
"""

from datetime import date, timedelta

MONDAY, THURSDAY = 0, 3
JUNETEENTH_BEGAN = 2021


def nth(year, month, weekday, n):
    first = date(year, month, 1)
    return first + timedelta(days=(weekday - first.weekday()) % 7 + 7 * (n - 1))


def federal_holidays(year):
    last_of_may = date(year, 5, 31)
    found = {
        date(year, 1, 1),
        nth(year, 1, MONDAY, 3),  # Martin Luther King Jr. Day
        nth(year, 2, MONDAY, 3),  # Washington's Birthday
        last_of_may - timedelta(days=last_of_may.weekday()),  # Memorial Day
        date(year, 7, 4),
        nth(year, 9, MONDAY, 1),  # Labor Day
        nth(year, 10, MONDAY, 2),  # Columbus Day
        date(year, 11, 11),
        nth(year, 11, THURSDAY, 4),  # Thanksgiving
        date(year, 12, 25),
    }
    if year >= JUNETEENTH_BEGAN:
        found.add(date(year, 6, 19))
    return found


def is_federal_holiday(day):
    return day in federal_holidays(day.year)
