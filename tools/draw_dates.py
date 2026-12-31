"""Draw the ordinary dates for the next study, following studies/ten-military-events/RULES.md.

The seed is the ID of the commit that approved the rules, so nobody chose it.
Run with --check to list how many dates each event can use, without drawing.
"""

import json
import random
import sys
from datetime import date, timedelta

SEED = "f93e3b168f7ca48d00fe1d034f92c0122de61fb7"

# Letters coded as hostilities or imminent hostilities, June 2009 through 2026.
# Dates only, from NYU Law's database: https://warpowers.lawandsecurity.org/
LETTERS = [
    date.fromisoformat(d)
    for d in """
    2011-03-21 2014-08-08 2014-08-17 2014-09-01 2014-09-08 2014-09-23
    2014-09-23 2016-10-14 2017-04-08 2018-04-15 2021-02-27 2021-06-29
    2022-08-25 2023-03-25 2023-10-27 2023-11-10 2023-11-14 2023-11-22
    2023-12-27 2024-01-12 2024-01-24 2024-01-25 2024-02-04 2024-02-05
    2024-02-26 2025-03-28 2025-06-23 2025-09-04 2026-01-05 2026-03-02
    2026-03-09 2026-06-12 2026-06-29 2026-07-10 2026-08-03 2026-09-03
    """.split()
]

EVENTS = [
    date.fromisoformat(d)
    for d in """
    2011-03-19 2014-08-08 2016-10-12 2017-04-06 2018-04-13
    2021-02-25 2022-08-23 2023-03-23 2025-03-15 2026-01-03
    """.split()
]


def candidates(event, taken):
    """Return the ordinary dates still open to one event, in date order."""
    found = []
    for week in range(-26, 27):
        day = event + timedelta(weeks=week)
        near_letter = any(-56 <= (letter - day).days <= 27 for letter in LETTERS)
        overlaps = any(abs((other - day).days) < 56 for other in taken)
        if not near_letter and not overlaps:
            found.append(day)
    return found


def draw(seed=SEED):
    """Draw up to two dates per event, in event order, never redrawing."""
    rng = random.Random(seed)
    taken = list(EVENTS)
    result = {}
    for event in EVENTS:
        result[event] = []
        for _ in range(2):
            options = candidates(event, taken)
            if not options:
                break
            day = options[int(rng.random() * len(options))]
            taken.append(day)
            result[event].append(day)
    return result


if __name__ == "__main__":
    if "--check" in sys.argv:
        for event in EVENTS:
            print(event, len(candidates(event, EVENTS)))
    else:
        drawn = {str(e): [str(d) for d in days] for e, days in draw().items()}
        print(json.dumps({"seed": SEED, "ordinary_dates": drawn}, indent=2))
