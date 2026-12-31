"""Extra results shown beside a many-event study. They can't change its headline.

Works only from the finished result of study_calculator.py:

1. Drop size: did event stories drop further, not just more often?
2. Likely range for the difference in how often stories fell.
3. Leave one event out: does one event decide the answer?
"""

from collections import Counter
from fractions import Fraction
from math import inf

from study_calculator import CLEAR, gap, headline, is_clear, relabel, source_result


def shares_of(source):
    """Recover {event: [ordinary dates]} and every date's share from a result."""
    groups, shares = {}, {}
    for event in source["events"]:
        groups[event["date"]] = [d["date"] for d in event["ordinary"]]
        for row in (event, *event["ordinary"]):
            share = row["share"]
            shares[row["date"]] = None if share is None else Fraction(share)
    return groups, shares


def usable_groups(groups, values):
    """Each event's value with its ordinary dates' values, as the main test uses them."""
    found = []
    for event, ordinary in groups.items():
        others = [values[d] for d in ordinary if values[d] is not None]
        if values[event] is not None and others:
            found.append([values[event], *others])
    return found


def ranks(changes):
    """Place changes from 0 (biggest drop) to 100 (biggest rise). Ties share a place."""
    ordered = sorted(changes)
    first, count = {}, Counter(ordered)
    for n, change in enumerate(ordered):
        first.setdefault(change, n)
    last = max(len(ordered) - 1, 1)
    return [
        100 * (first[c] + Fraction(count[c] - 1, 2)) / Fraction(last) for c in changes
    ]


def drop_size(source, groups):
    """Relabel the average rank of each date's stories."""
    stories = source["changes"]
    placed = {d: [] for e, ordinary in groups.items() for d in (e, *ordinary)}
    for story, rank in zip(
        stories, ranks([Fraction(s["change_exact"]) for s in stories])
    ):
        placed[story["date"]].append(rank)
    values = {d: sum(r) / Fraction(len(r)) if r else None for d, r in placed.items()}
    used = usable_groups(groups, values)
    if not used:
        return {"clear": False, "direction": None, "rank_difference": None}
    difference, as_large, combinations = relabel(used)
    return {
        "clear": is_clear(as_large, combinations),
        "direction": "further"
        if difference < 0
        else "less_far"
        if difference
        else "same",
        "rank_difference": float(difference),
        "as_large": as_large,
        "combinations": combinations,
    }


def likely_range(groups):
    """The differences, in percentage points, that the relabeling test can't rule out.

    Suppose events truly add x to a share. Take x off each event and relabel. A
    combination that is A + Bx is at least as large as the real one, D - Gx, when x lies
    between (D - A) / (G + B) and (D + A) / (G - B). So each combination covers one
    stretch around the measured difference, and the range is where more than 5% of them
    overlap. It leaves out zero exactly when the main test is clear.
    """
    if not groups:
        return None
    ways = Counter({(Fraction(0), Fraction(0)): 1})
    for shares in groups:
        steps = [
            (gap(shares, n), Fraction(-1) if n == 0 else Fraction(1, len(shares) - 1))
            for n in range(len(shares))
        ]
        added = Counter()
        for (a, b), count in ways.items():
            for step_a, step_b in steps:
                added[a + step_a, b + step_b] += count
        ways = added
    size = len(groups)
    actual = sum(gap(shares, 0) for shares in groups)
    combinations = sum(ways.values())
    ends = []
    for (a, b), count in ways.items():
        one = (actual - a) / (size + b) if size + b else None
        two = (actual + a) / (size - b) if size - b else None
        if one is None or two is None:
            ends.append((-inf, inf, count))  # As large whatever x is.
        else:
            ends.append((min(one, two), max(one, two), count))

    def edge(found):
        covered = 0
        for end, count in found:
            covered += count
            if Fraction(covered, combinations) > CLEAR:
                return end

    high = edge(sorted(((e[1], e[2]) for e in ends), reverse=True))
    low = edge(sorted((e[0], e[2]) for e in ends))
    # A share can't differ by more than 100 points.
    return [100 * float(max(low, -1)), 100 * float(min(high, 1))]


def answer(result):
    return result["direction"] if result["clear"] else None


def without_each_event(sources):
    """Rerun each source, and the TV headline, with one event missing."""
    parts = {name: shares_of(source) for name, source in sources.items()}
    found = {}
    for event in next(iter(parts.values()))[0]:
        found[event] = {
            name: source_result({e: o for e, o in groups.items() if e != event}, shares)
            for name, (groups, shares) in parts.items()
        }
    return found


def extras(result):
    """Return the extra results. The study's own result is left untouched."""
    tv = result["tv"]
    left_out = without_each_event(tv["sources"])
    found = {
        "tv": {name: source_extras(s, name, left_out) for name, s in tv["sources"].items()},
        "events_that_change_headline": [
            event
            for event, sources in left_out.items()
            if answer(headline(sources)) != answer(tv["headline"])
        ],
        "articles": None,
    }  # fmt: skip
    if result["articles"]["status"] == "reported":
        sources = result["articles"]["sources"]
        without = without_each_event(sources)
        found["articles"] = {
            name: source_extras(s, name, without) for name, s in sources.items()
        }
    return found


def source_extras(source, name, left_out):
    groups, shares = shares_of(source)
    return {
        "drop_size": drop_size(source, groups),
        "likely_range_points": likely_range(usable_groups(groups, shares)),
        "without_each_event": {
            event: {
                key: found[name][key]
                for key in ("clear", "direction", "difference_points")
            }
            for event, found in left_out.items()
        },
        "events_that_change_answer": [
            event
            for event, found in left_out.items()
            if answer(found[name]) != answer(source)
        ],
    }


def describe(name, found):
    size, span = found["drop_size"], found["likely_range_points"]
    said = {"further": "dropped further", "less_far": "dropped less far"}
    lines = [
        f"{name}: event stories {said[size['direction']]} than ordinary ones, clearly."
        if size["clear"]
        else f"{name}: we can't tell whether event stories dropped further."
    ]
    if span:
        lines.append(
            f"  Likely range: {span[0]:+.0f} to {span[1]:+.0f} percentage points. "
            "Above zero means stories fell more often around events."
        )
    changed = found["events_that_change_answer"]
    lines.append(
        f"  Leaving out one of these events changes the main answer: {', '.join(changed)}."
        if changed
        else "  Leaving out any one event gives the same main answer."
    )
    return lines


def summary(found):
    lines = ["", "Extra results. These can't change the headline.", ""]
    for name, source in found["tv"].items():
        lines += describe(name, source)
    for source in (found["articles"] or {}).values():
        lines += describe("Online articles", source)
    changed = found["events_that_change_headline"]
    lines.append(
        f"The TV headline changes without one of these events: {', '.join(changed)}."
        if changed
        else "The TV headline is the same without any one event."
    )
    return "\n".join(lines) + "\n"
