"""Work out the result of a many-event news study from its daily counts.

Follows studies/ten-military-events/RULES.md. It reads
one JSON file and never collects data:

    python3 study_calculator.py study.json [--json result.json]

INPUT. Every list below holds one row for each combination it names.

    {"schema": 1,
     "data_kind": "synthetic" or "observed",
     "design": {
       "ordinary_dates": {event date: [its ordinary dates]},
       "stories": [the contents of the study's stories.json]},
     "tv": {
       "channels": [three channel names],
       "totals": [{"date", "source", "daily": {day: recorded seconds}}],
       "counts": [{"date", "search", "source", "daily": {day: mentions},
                   "capped_days": [days that reached the search limit]}],
       "checks": [{"date", "search", "samples": [
                   {"source", "window": "before" or "after",
                    "available", "right", "wrong", "unclear"}]}]},
     "articles": null, or the same three lists with "articles" as the source and
       all articles that day as the total, plus
       "full_text": whether searches match the full text,
       "outlets": {date: outlets with an article in all eight weeks}}

"date" is an event or an ordinary date (Day 0), and "search" is the story's
phrase. "daily" needs exactly 56 days: 28 before Day 0, then Day 0 and the next
27. Counts must already have passed the two-matching-runs rule. "available" is
how many excerpts or headlines there were to draw from. A check may be left out
only for a story that is withheld everywhere anyway. Articles need no counts for
a date that fails the coverage check.
"""

import argparse
import json
from collections import Counter
from datetime import date, timedelta
from fractions import Fraction
from math import lcm, prod
from pathlib import Path
from statistics import median

from common import encode_json
from federal_holidays import is_federal_holiday
from tv_comparison import (
    LESS,
    MAXIMUM_WRONG,
    MINIMUM_AIRTIME,
    MINIMUM_MENTIONS,
    MORE,
    WEEK,
    WINDOW_DAYS,
    WINDOWS,
    compare,
    measure,
    percent_change,
    require,
    without_peak,
)

# Fixed by the approved rules. A change belongs in the rules first.
CLEAR = Fraction(1, 20)
CHANNELS = 3
CHANNELS_NEEDED = 2
ARTICLES = "articles"
SAMPLE = {"tv": 4, ARTICLES: 12}  # Excerpts per window on each source.
MINIMUM_OUTLETS = 10
MAXIMUM_TOTAL_CHANGE = Fraction(1, 4)
USABLE_EVENTS = Fraction(8, 10)

# Choices where the rules can be read more than one way. Each takes the reading
# that makes a clear result harder, unless the wording plainly points elsewhere.
#
# 1. "The headline may say clear only if" two channels agree. If the third is
#    clear the other way, the headline does not say clear.
OPPOSING_CHANNEL_BLOCKS = True
# 2. TV rules count unclear excerpts as wrong. The article rule says "clearly
#    about something else", so an unclear headline is not wrong.
WRONG = {"tv": ("wrong", "unclear"), ARTICLES: ("wrong",)}
# 3. "8 of the 10 events" becomes the same share of a design of another size.
# 4. The 24 excerpts are judged together, not channel by channel, because the
#    rule withholds "that story".
# 5. A date with no measurable story can't take a turn as the pretend event, so
#    a group with one missing ordinary date has two choices, not three.
# 6. A withheld story's counts are shown, but no percent change.

OUTCOMES = {"less": "fell", "more": "rose", "no_change": "no_clear_change"}
TABLES = {"totals", "counts", "checks"}


# ---- Reading the input ----


def fields(row, expected, name):
    require(
        isinstance(row, dict) and set(row) == set(expected),
        f"Unexpected fields in {name}: need {sorted(expected)}",
    )


def whole(value, name):
    require(
        type(value) is int and value >= 0, f"{name}: {value!r} is not a whole number"
    )


def window_days(day0):
    """The 56 measured days. Day 0 is the first day of the after window."""
    start = date.fromisoformat(day0)
    return [
        (start + timedelta(n)).isoformat() for n in range(-WINDOW_DAYS, WINDOW_DAYS)
    ]


def series(daily, day0, name):
    """Return the daily numbers in date order."""
    days = window_days(day0)
    require(
        isinstance(daily, dict) and set(daily) == set(days),
        f"{name}: needs exactly the 56 days around {day0}",
    )
    for day in days:
        whole(daily[day], f"{name} {day}")
    return [daily[day] for day in days]


def index(rows, keys, columns, name):
    """Index rows by their key columns, refusing a duplicate."""
    found = {}
    for row in rows:
        fields(row, columns, name)
        key = tuple(row[k] for k in keys)
        require(key not in found, f"{name}: duplicate row for {key}")
        found[key] = row
    return found


def complete(found, needed, allowed, name):
    missing, extra = set(needed) - set(found), set(found) - set(allowed)
    require(not extra, f"{name}: unexpected {sorted(extra)[:3]}")
    require(not missing, f"{name}: missing {sorted(missing)[:3]}")


def read_design(design):
    """Return {event: [ordinary dates]} and {date: [(search, story)]}."""
    fields(design, ("ordinary_dates", "stories"), "the design")
    groups = {e: sorted(design["ordinary_dates"][e]) for e in sorted(design["ordinary_dates"])}  # fmt: skip
    require(groups, "The design has no events")
    kinds = {}
    for event, ordinary in groups.items():
        for day in (event, *ordinary):
            require(day not in kinds, f"{day} is used twice in the design")
            require(
                date.fromisoformat(day).weekday()
                == date.fromisoformat(event).weekday(),
                f"{day} is not on the same weekday as {event}",
            )
            kinds[day] = ("event" if day == event else "ordinary", event)
    rows = design["stories"]
    require(
        sorted((r["date"], r["kind"], r["matched_event"]) for r in rows)
        == sorted((day, *kind) for day, kind in kinds.items()),
        "The stories' dates do not match the events and ordinary dates",
    )
    stories = {}
    for row in rows:
        stories[row["date"]] = [(s["search"], s["story"]) for s in row["stories"]]
        searches = [search for search, _ in stories[row["date"]]]
        require(searches, f"{row['date']} has no stories")
        require(
            len(set(searches)) == len(searches),
            f"{row['date']}: a search phrase is used twice",
        )
    return groups, stories


def failed_check(check, kind, sources, counts):
    """Whether too many of a story's excerpts are about something else."""
    name = f"Check for {check['date']} {check['search']!r}"
    samples = index(
        check["samples"],
        ("source", "window"),
        ("source", "window", "available", "right", "wrong", "unclear"),
        name,
    )
    require(
        set(samples) == {(s, w) for s in sources for w in WINDOWS},
        f"{name}: needs samples for each source and window",
    )
    checked = wrong = 0
    for (source, window), sample in samples.items():
        for field in ("available", "right", "wrong", "unclear"):
            whole(sample[field], name)
        size = sample["right"] + sample["wrong"] + sample["unclear"]
        expected = min(SAMPLE[kind], sample["available"])
        require(size == expected, f"{name}: {source} {window} needs {expected}")
        half = counts[source][:WINDOW_DAYS] if window == "before" else counts[source][WINDOW_DAYS:]  # fmt: skip
        require(
            size or not sum(half),
            f"{name}: {source} {window} has matches but no excerpts",
        )
        checked += size
        wrong += sum(sample[field] for field in WRONG[kind])
    return wrong > MAXIMUM_WRONG * checked


# ---- One story on one source ----


def low_days(totals, step=1):
    """Positions of days with under half the median, or nothing at all.

    A step of 7 compares each day only with the same day of the week.
    """
    return [
        n
        for n, total in enumerate(totals)
        if not total or total < MINIMUM_AIRTIME * Fraction(median(totals[n % step :: step]))
    ]  # fmt: skip


def pooled(days, kind):
    found = measure(days) if sum(d[2] for d in days) else None
    count, total = sum(d[1] for d in days), sum(d[2] for d in days)
    if found is None:
        rate = None
    else:
        rate = found["per_hour"] if kind == "tv" else count / total
    return {"count": count, "total": total, "rate": rate}


def tv_notes(days):
    """What the TV rules say to show beside a result. None of it changes one."""
    before, after = days[:WINDOW_DAYS], days[WINDOW_DAYS:]
    half = WINDOW_DAYS // 2
    trend = percent_change(measure(before[:half]), measure(before[half:]))
    result = compare(before, after)["outcome"]
    checks = {
        "first_day": compare(before[1:], after[1:]),
        "first_week": compare(before[WEEK:], after[WEEK:]),
        "peak_day": compare(without_peak(before)[0], without_peak(after)[0]),
    }
    return {
        "already_falling": bool(trend and trend[0] <= LESS),
        "rising": bool(trend and trend[0] >= MORE),
        "checks_that_differ": [n for n, c in checks.items() if c["outcome"] != result],
    }


def story_result(kind, days, reasons):
    """Judge one story from its (day, count, total) rows.

    `reasons` are any already found for withholding it.
    """
    before, after = days[:WINDOW_DAYS], days[WINDOW_DAYS:]
    shown = {"before": pooled(before, kind), "after": pooled(after, kind)}
    if shown["before"]["count"] < MINIMUM_MENTIONS:
        reasons = [*reasons, {"reason": "too_few"}]
    if reasons:
        return shown | withheld(reasons)
    ratio, percent = percent_change(measure(before), measure(after))
    return (
        shown
        | {
            "outcome": OUTCOMES[compare(before, after)["outcome"]],
            "reasons": [],
            "percent_change": percent,
            "change_exact": str(ratio - 1),
        }
        | (tv_notes(days) if kind == "tv" else {})
    )


def withheld(reasons):
    return {
        "outcome": "withheld",
        "reasons": reasons,
        "percent_change": None,
        "change_exact": None,
    }


# ---- One source across all dates ----


def share_that_fell(outcomes):
    """Share of measurable stories that fell, or None if none is measurable."""
    measurable = [o for o in outcomes if o != "withheld"]
    if not measurable:
        return None
    return Fraction(measurable.count("fell"), len(measurable))


def gap(shares, chosen):
    """One date's share minus the average of the others in its group."""
    others = [s for n, s in enumerate(shares) if n != chosen]
    return shares[chosen] - sum(others) / Fraction(len(others))


def relabel(groups):
    """Compare the events with every way of relabeling the dates.

    Each group lists its usable shares, event first. Returns the average
    difference, how many combinations are at least as large in either direction,
    and how many there are. Adding up totals group by group counts every
    combination exactly without listing each one.
    """
    gaps = [[gap(shares, n) for n in range(len(shares))] for shares in groups]
    scale = lcm(*(g.denominator for group in gaps for g in group))
    whole_gaps = [[int(g * scale) for g in group] for group in gaps]
    ways = Counter({0: 1})
    for group in whole_gaps:
        added = Counter()
        for total, count in ways.items():
            for g in group:
                added[total + g] += count
        ways = added
    actual = sum(group[0] for group in whole_gaps)
    as_large = sum(count for total, count in ways.items() if abs(total) >= abs(actual))
    return (
        Fraction(actual, scale * len(groups)),
        as_large,
        prod(len(group) for group in groups),
    )


def is_clear(as_large, combinations):
    return Fraction(as_large, combinations) <= CLEAR


def source_result(groups, shares):
    """Compare each event with its own ordinary dates, then test the average."""
    events, used = [], []
    for event, ordinary in groups.items():
        usable = [shares[d] for d in ordinary if shares[d] is not None]
        left_out = None
        if shares[event] is None:
            left_out = "no_measurable_story"
        elif not usable:
            left_out = "no_usable_ordinary_date"
        else:
            used.append([shares[event], *usable])
        events.append(
            {
                "date": event,
                "share": text(shares[event]),
                "ordinary": [{"date": d, "share": text(shares[d])} for d in ordinary],
                "difference": None if left_out else text(gap(used[-1], 0)),
                "left_out": left_out,
            }
        )
    difference, as_large, combinations = relabel(used) if used else (None, None, None)
    return {
        "clear": bool(used) and is_clear(as_large, combinations),
        "direction": direction(difference),
        "difference_points": None if difference is None else float(100 * difference),
        "difference_exact": text(difference),
        "as_large": as_large,
        "combinations": combinations,
        "events_used": len(used),
        "events": events,
    }


def text(value):
    return None if value is None else str(value)


def direction(difference):
    """Whether event stories fell more or less often than ordinary ones."""
    if difference is None:
        return None
    if not difference:
        return "same"
    return "more_often" if difference > 0 else "less_often"


def headline(sources):
    """The TV headline. Articles are never passed in."""
    clear = {name: s["direction"] for name, s in sources.items() if s["clear"]}
    sizes = Counter(clear.values())
    agreed = [d for d, count in sizes.items() if count >= CHANNELS_NEEDED]
    if OPPOSING_CHANNEL_BLOCKS and len(sizes) > 1:
        agreed = []
    return {
        "clear": bool(agreed),
        "direction": agreed[0] if agreed else None,
        "clear_channels": clear,
    }


# ---- The whole study ----


def measure_kind(kind, data, sources, groups, stories, bad_dates):
    """Results for TV's channels, or for articles.

    `bad_dates` are dates the article coverage check rules out.
    """
    totals = {
        key: series(row["daily"], key[0], f"{key[1]} total")
        for key, row in read_totals(data, sources, stories).items()
    }
    wanted = {(d, search) for d, found in stories.items() for search, _ in found}
    counts = index(
        data["counts"],
        ("date", "search", "source"),
        ("date", "search", "source", "daily", "capped_days"),
        f"{kind} counts",
    )
    complete(
        counts,
        {(*w, s) for w in wanted if w[0] not in bad_dates for s in sources},
        {(*w, s) for w in wanted for s in sources},
        f"{kind} counts",
    )
    checks = index(
        data["checks"],
        ("date", "search"),
        ("date", "search", "samples"),
        f"{kind} checks",
    )
    complete(checks, (), wanted, f"{kind} checks")

    kinds = {d: "event" if d in groups else "ordinary" for d in stories}
    results = {source: [] for source in sources}
    for day0 in sorted(stories):
        days = window_days(day0)
        for search, story in sorted(stories[day0]):
            name = f"{day0} {search!r}"
            daily = {
                s: series(counts[day0, search, s]["daily"], day0, f"{s} {name}")
                for s in sources
                if (day0, search, s) in counts
            }
            check = checks.get((day0, search))
            require(
                not check or len(daily) == len(sources),
                f"{kind} counts: missing {name}, which has a check",
            )
            wrong = check and failed_check(check, kind, sources, daily)
            for source in sources:
                label = {
                    "date": day0,
                    "kind": kinds[day0],
                    "search": search,
                    "story": story,
                }
                bad = [{"reason": "date_not_usable"}] if day0 in bad_dates else []
                if source not in daily:
                    empty = {"before": None, "after": None}
                    results[source].append(label | empty | withheld(bad))
                    continue
                total = totals[day0, source]
                if kind == ARTICLES:
                    require(
                        all(c <= t for c, t in zip(daily[source], total)),
                        f"{name}: more matching articles than articles",
                    )
                else:
                    low = [days[n] for n in low_days(total)]
                    if low:
                        bad.append({"reason": "low_day", "days": low})
                capped = sorted(counts[day0, search, source]["capped_days"])
                require(
                    set(capped) <= set(days),
                    f"{name}: a search-limit day is outside the 56 days",
                )
                if capped:
                    bad.append({"reason": "search_limit", "days": capped})
                if wrong:
                    bad.append({"reason": "wrong_matches"})
                result = story_result(kind, list(zip(days, daily[source], total)), bad)
                require(
                    check or result["outcome"] == "withheld",
                    f"{name} is measurable, so it needs an excerpt check",
                )
                results[source].append(label | result)

    return {
        source: source_result(
            groups,
            {
                d: share_that_fell([r["outcome"] for r in found if r["date"] == d])
                for d in stories
            },
        )
        | {
            "changes": sorted(
                (r for r in found if r["outcome"] != "withheld"),
                key=lambda r: (Fraction(r["change_exact"]), r["date"], r["search"]),
            ),
            "withheld": [r for r in found if r["outcome"] == "withheld"],
        }
        for source, found in results.items()
    }


def read_totals(data, sources, stories):
    found = index(
        data["totals"], ("date", "source"), ("date", "source", "daily"), "totals"
    )
    needed = {(d, s) for d in stories for s in sources}
    complete(found, needed, needed, "totals")
    return found


def article_dates(data, stories):
    """Apply the follow-up's coverage limits to each date.

    They are the approved limits, except that a low day is excused if it is a federal
    holiday and has at least one article.
    """
    outlets = data["outlets"]
    require(set(outlets) == set(stories), "Each date needs an outlet count")
    found = {}
    for (day0, _), row in sorted(read_totals(data, [ARTICLES], stories).items()):
        whole(outlets[day0], f"{day0} outlets")
        totals = series(row["daily"], day0, "article total")
        before, after = sum(totals[:WINDOW_DAYS]), sum(totals[WINDOW_DAYS:])
        reasons = []
        if outlets[day0] < MINIMUM_OUTLETS:
            reasons.append("few_outlets")
        days = window_days(day0)
        low = low_days(totals, WEEK)
        if any(
            not totals[n] or not is_federal_holiday(date.fromisoformat(days[n]))
            for n in low
        ):
            reasons.append("low_day")
        if not before or abs(after - before) > MAXIMUM_TOTAL_CHANGE * before:
            reasons.append("total_changed")
        found[day0] = {"usable": not reasons, "reasons": reasons}
    return found


def article_result(data, groups, stories, tv_headline):
    if data is None:
        return {"status": "not_supplied"}
    fields(data, TABLES | {"full_text", "outlets"}, "articles")
    require(type(data["full_text"]) is bool, "full_text must be true or false")
    dates = article_dates(data, stories)
    usable = [
        event
        for event, ordinary in groups.items()
        if dates[event]["usable"] and any(dates[d]["usable"] for d in ordinary)
    ]
    found = {"dates": dates, "events_usable": usable, "full_text": data["full_text"]}
    if not data["full_text"] or len(usable) < USABLE_EVENTS * len(groups):
        return found | {"status": "dropped"}
    bad = {d for d, r in dates.items() if not r["usable"]}
    sources = measure_kind(ARTICLES, data, [ARTICLES], groups, stories, bad)
    result = sources[ARTICLES]
    said = result["direction"] if result["clear"] else None
    return found | {
        "status": "reported",
        "sources": sources,
        # Any difference is reported, including clear against "we can't tell".
        "same_as_tv": said == tv_headline["direction"],
    }


def calculate(study):
    fields(study, ("schema", "data_kind", "design", "tv", "articles"), "the study")
    require(study["schema"] == 1, "Unknown schema")
    require(study["data_kind"] in ("observed", "synthetic"), "Unknown data kind")
    groups, stories = read_design(study["design"])
    tv = study["tv"]
    fields(tv, TABLES | {"channels"}, "tv")
    channels = tv["channels"]
    require(
        len(channels) == len(set(channels)) == CHANNELS,
        "TV needs three channels",
    )
    sources = measure_kind("tv", tv, channels, groups, stories, set())
    top = headline(sources)
    return {
        "schema": 1,
        "data_kind": study["data_kind"],
        "events": len(groups),
        "ordinary_dates": sum(map(len, groups.values())),
        "stories": sum(map(len, stories.values())),
        "tv": {"headline": top, "sources": sources},
        "articles": article_result(study["articles"], groups, stories, top),
    }


# ---- Plain-English summary ----

SAID = {"more_often": "more often", "less_often": "less often"}


def describe(name, source):
    outcomes = Counter(s["outcome"] for s in source["changes"])
    lines = [
        f"{name}: {outcomes['fell']} stories fell, {outcomes['rose']} rose, "
        f"{outcomes['no_clear_change']} showed no clear change and "
        f"{len(source['withheld'])} were withheld."
    ]
    if not source["events_used"]:
        return [*lines, "  We can't tell. No event could be compared."]
    points = source["difference_points"]
    if points:
        compared = (
            f"Stories fell {SAID[source['direction']]} around events than on ordinary "
            f"dates, by {abs(points):.1f} percentage points on average."
        )
    else:
        compared = "Stories fell equally often around events and on ordinary dates."
    lines.append(f"  {compared}")
    verdict = "Clear" if source["clear"] else "We can't tell"
    lines.append(
        f"  {verdict}: "
        f"{source['as_large']:,} of {source['combinations']:,} relabelings "
        f"({100 * source['as_large'] / source['combinations']:.2f}%) gave a "
        "difference at least as large."
    )
    left_out = [e["date"] for e in source["events"] if e["left_out"]]
    if left_out:
        lines.append(f"  Events left out: {', '.join(left_out)}.")
    return lines


def summary(result):
    top = result["tv"]["headline"]
    lines = ["MADE-UP DATA. Not a finding.", ""] if result["data_kind"] == "synthetic" else []  # fmt: skip
    lines += [
        f"{result['events']} events, {result['ordinary_dates']} ordinary dates, "
        f"{result['stories']} stories.",
        "",
        f"TV: clear. Stories fell {SAID[top['direction']]} around events than on "
        "ordinary dates."
        if top["clear"]
        else "TV: we can't tell whether stories fell more or less often around events.",
        "",
    ]
    for name, source in result["tv"]["sources"].items():
        lines += describe(name, source)
    articles = result["articles"]
    lines.append("")
    if articles["status"] == "reported":
        lines += describe("Online articles, a follow-up added after the coverage check", articles["sources"][ARTICLES])  # fmt: skip
        if not articles["same_as_tv"]:
            lines.append("  TV and articles do not give the same answer.")
    elif articles["status"] == "dropped":
        lines.append("Online articles were dropped: too little usable coverage.")
    else:
        lines.append("Online articles: no data supplied.")
    lines += ["", "This can't show why coverage changed or what anyone intended."]
    return "\n".join(lines) + "\n"


def unique_keys(pairs):
    require(len({k for k, _ in pairs}) == len(pairs), "A key appears twice in the file")
    return dict(pairs)


def read_study(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("study", type=Path)
    parser.add_argument("--json", type=Path, help="also save the full result here")
    options = parser.parse_args()
    result = calculate(read_study(options.study))
    # Imported here because the extras are built on this module.
    import study_extras

    found = study_extras.extras(result)
    if options.json:
        options.json.write_bytes(encode_json(result | {"extras": found}))
    print(summary(result) + study_extras.summary(found), end="")


if __name__ == "__main__":
    main()
