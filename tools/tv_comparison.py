"""Compare how often a name was spoken on TV before and after an event.

Follows the approved TV rules. This command never collects data. Its page is
marked as a local preview unless --release is given.
"""

import argparse
import csv
import json
import shlex
from collections import Counter
from datetime import date, datetime, timedelta
from fractions import Fraction
from html import escape
from pathlib import Path
from statistics import median
from string import Template

from common import (
    canonical,
    digest,
    display_name,
    encode_json,
    input_hashes,
    scratch_output,
    validated_brand,
)

# Fixed by the approved rules. A change belongs in the rules first.
WINDOW_DAYS = 28
WEEK = 7
LESS, MORE = Fraction(3, 4), Fraction(5, 4)
MINIMUM_MENTIONS = 100
MINIMUM_AIRTIME = Fraction(1, 2)
MAXIMUM_WRONG = Fraction(1, 10)
SAMPLE = 50
RUN_GAP = timedelta(hours=1)
REPOSITORY = "https://github.com/untwist/dog-the-wag-research"

WINDOWS = ("before", "after")
WORDING = {
    "less": "Mentioned {term} less often",
    "more": "Mentioned {term} more often",
    "no_change": "No clear change",
    "too_few": "Too few mentions to say",
    "withheld": "Result withheld",
}
SHORT = {
    "less": "Less often",
    "more": "More often",
    "no_change": "No clear change",
    "too_few": "Too few to say",
}
STUDY_KEYS = {
    "schema",
    "data_kind",
    "story",
    "term",
    "context_term",
    "event",
    "before_start",
    "source",
    "channels",
    "airtime",
    "runs",
    "match_check",
    "developments",
    "changes_after_counts",
    "news_days",
    "limitations",
    "challenges",
}
COUNT_FIELDS = [
    "day",
    "channel",
    "story_mentions",
    "context_mentions",
    "story_capped",
    "context_capped",
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_rows(path, fields):
    with path.open(encoding="utf-8", newline="") as lines:
        reader = csv.DictReader(lines)
        require(reader.fieldnames == fields, f"{path.name}: expected columns {fields}")
        rows = list(reader)
    require(
        all(None not in row and None not in row.values() for row in rows),
        f"{path.name}: a row has the wrong number of columns",
    )
    return rows


def whole(value, name, maximum=None):
    require(
        value.isascii() and value.isdigit(), f"{name}: {value!r} is not a whole number"
    )
    number = int(value)
    require(maximum is None or number <= maximum, f"{name}: {number} is too large")
    return number


def roster(rows, days, channels, name):
    """Index rows by day and channel, requiring exactly one row for each."""
    keys = [(row["day"], row["channel"]) for row in rows]
    expected = {(day, channel) for day in days for channel in channels}
    require(len(keys) == len(set(keys)), f"{name}: duplicate day and channel")
    require(
        set(keys) == expected, f"{name}: days or channels are missing or unexpected"
    )
    return dict(zip(keys, rows))


def read_run(path, days, channels):
    rows = roster(read_rows(path, COUNT_FIELDS), days, channels, path.name)
    return {
        key: {
            field: whole(row[field], path.name, 1 if field.endswith("capped") else None)
            for field in COUNT_FIELDS[2:]
        }
        for key, row in rows.items()
    }


def agreed_run(study, folder, days, channels):
    """Return the counts that two separate complete runs both produced."""
    runs = study["runs"]
    require(len(runs) >= 2, "Two complete runs are needed before any comparison")
    times = [
        (
            datetime.fromisoformat(r["started_at"]),
            datetime.fromisoformat(r["finished_at"]),
        )
        for r in runs
    ]
    require(
        all(t.utcoffset() is not None for pair in times for t in pair),
        "Run times need a time zone",
    )
    require(
        all(start <= finish for start, finish in times), "A run ends before it starts"
    )
    require(
        all(
            later[0] - earlier[1] >= RUN_GAP for earlier, later in zip(times, times[1:])
        ),
        "Runs must be at least an hour apart",
    )
    files = [run["counts"] for run in runs]
    require(len(set(files)) == len(files), "Each run needs its own counts file")
    counts = [read_run(folder / name, days, channels) for name in files]
    for index, first in enumerate(counts):
        for other in range(index + 1, len(counts)):
            if counts[other] == first:
                return first, [files[index], files[other]]
    raise ValueError("No two runs match. Stop and report it before comparing anything")


def match_check(study, folder, channels):
    """Summarize the transcript check, or refuse a search that failed it."""
    check = study["match_check"]
    if check is None:
        return None
    path = folder / check["excerpts"]
    rows = read_rows(path, ["excerpt_id", "channel", "window", "verdict"])
    ids = [row["excerpt_id"] for row in rows]
    require(len(ids) == len(set(ids)), f"{path.name}: duplicate excerpt")
    require(
        all(row["verdict"] in ("right", "wrong", "unclear") for row in rows),
        f"{path.name}: verdicts are right, wrong or unclear",
    )
    sizes = Counter((row["channel"], row["window"]) for row in rows)
    require(
        set(sizes) <= {(c, w) for c in channels for w in WINDOWS},
        f"{path.name}: unexpected channel or window",
    )
    summary = {}
    for channel in channels:
        for window in WINDOWS:
            expected = min(SAMPLE, check["available"][channel][window])
            require(
                sizes[channel, window] == expected,
                f"{path.name}: {channel} {window} needs {expected} excerpts",
            )
        verdicts = Counter(r["verdict"] for r in rows if r["channel"] == channel)
        total = sum(verdicts.values())
        wrong = verdicts["wrong"] + verdicts["unclear"]
        require(
            wrong <= MAXIMUM_WRONG * total,
            f"{channel}: {wrong} of {total} excerpts are wrong or unclear. "
            "Fix the search before comparing anything",
        )
        summary[channel] = {
            "checked": total,
            "wrong_or_unclear": wrong,
            "wrong_or_unclear_by_window": {
                window: sum(
                    r["channel"] == channel
                    and r["window"] == window
                    and r["verdict"] != "right"
                    for r in rows
                )
                for window in WINDOWS
            },
        }
    return summary


def read_study(path):
    study = json.loads(path.read_text(encoding="utf-8"))
    require(
        isinstance(study, dict) and set(study) == STUDY_KEYS, "Unexpected study fields"
    )
    require(study["schema"] == 1, "Unknown study schema")
    require(study["data_kind"] in ("observed", "synthetic"), "Unknown data kind")
    start = date.fromisoformat(study["before_start"])
    require(
        date.fromisoformat(study["event"]["date"]) == start + timedelta(WINDOW_DAYS),
        "The after window must start on the event date",
    )
    channels = [channel["id"] for channel in study["channels"]]
    require(channels and len(set(channels)) == len(channels), "Channels must be unique")
    names = [study["airtime"], *(run["counts"] for run in study["runs"])]
    if study["match_check"]:
        names.append(study["match_check"]["excerpts"])
    require(
        all(Path(name).name == name for name in names),
        "Input files must sit beside the study file",
    )
    days = [(start + timedelta(n)).isoformat() for n in range(2 * WINDOW_DAYS)]
    require(
        set(study["news_days"]) <= set(days[:WINDOW_DAYS]),
        "News days must fall in the before window",
    )
    return study, days, channels, [path, *(path.parent / name for name in names)]


def rate(mentions, seconds):
    return Fraction(mentions * 3600, seconds)


def measure(days):
    """Pool mentions and recorded time over a list of (day, mentions, seconds)."""
    mentions, seconds = sum(d[1] for d in days), sum(d[2] for d in days)
    return {
        "mentions": mentions,
        "airtime_sec": seconds,
        "per_hour": float(rate(mentions, seconds)),
    }


def percent_change(first, second):
    """Percent change between two measures, or None when the first is zero."""
    if not first["mentions"]:
        return None
    ratio = Fraction(second["mentions"] * first["airtime_sec"]) / (
        first["mentions"] * second["airtime_sec"]
    )
    return ratio, float(100 * (ratio - 1))


def compare(before, after):
    first, second = measure(before), measure(after)
    change = percent_change(first, second)
    if first["mentions"] < MINIMUM_MENTIONS:
        outcome = "too_few"
    elif change[0] <= LESS:
        outcome = "less"
    elif change[0] >= MORE:
        outcome = "more"
    else:
        outcome = "no_change"
    return {
        "before": first,
        "after": second,
        "percent_change": change and change[1],
        "outcome": outcome,
    }


def without_peak(days):
    """Leave out the day with the highest rate, the earliest one in a tie."""
    peak = max(days, key=lambda d: rate(d[1], d[2]))
    return [d for d in days if d is not peak], peak[0]


def analyze_channel(channel, days, counts, airtime, news_days=()):
    seconds = [airtime[day, channel] for day in days]
    typical = median(seconds)
    low = [
        day for day, s in zip(days, seconds) if not s or s < MINIMUM_AIRTIME * typical
    ]
    capped = [day for day in days if counts[day, channel]["story_capped"]]
    reasons = []
    if low:
        reasons.append({"reason": "low_airtime", "days": low})
    if capped:
        reasons.append({"reason": "search_limit", "days": capped})
    if reasons:
        return {"outcome": "withheld", "withheld": reasons}

    def series(field):
        return [(d, counts[d, channel][field], s) for d, s in zip(days, seconds)]

    story, context = series("story_mentions"), series("context_mentions")
    before, after = story[:WINDOW_DAYS], story[WINDOW_DAYS:]
    result = compare(before, after)
    half = WINDOW_DAYS // 2
    first, second = measure(before[:half]), measure(before[half:])
    change = percent_change(first, second)
    trimmed = without_peak(before), without_peak(after)
    checks = {
        "first_day": compare(before[1:], after[1:]),
        "first_week": compare(before[WEEK:], after[WEEK:]),
        "peak_day": compare(trimmed[0][0], trimmed[1][0])
        | {"left_out": [trimmed[0][1], trimmed[1][1]]},
    }
    context_capped = any(counts[day, channel]["context_capped"] for day in days)
    return result | {
        "trend_before": {
            "first_half": first,
            "second_half": second,
            "percent_change": change and change[1],
            "already_falling": bool(change and change[0] <= LESS),
            "rising": bool(change and change[0] >= MORE),
            "after_against_first_half": (
                percent_change(first, result["after"]) or (0, None)
            )[1],
        },
        "checks": checks,
        "without_news_days": compare(
            [d for d in before if d[0] not in news_days], after
        )
        if news_days
        else None,
        "checks_that_differ": [
            name for name, c in checks.items() if c["outcome"] != result["outcome"]
        ],
        "weeks": [
            {"start": story[n][0]} | measure(story[n : n + WEEK])
            for n in range(0, len(story), WEEK)
        ],
        "daily": [{"day": d[0]} | measure([d]) for d in story],
        "context_daily": None
        if context_capped
        else [{"day": d[0]} | measure([d]) for d in context],
    }


def analyze(path):
    study, days, channels, inputs = read_study(path)
    counts, matched = agreed_run(study, path.parent, days, channels)
    rows = read_rows(path.parent / study["airtime"], ["day", "channel", "airtime_sec"])
    airtime = {
        key: whole(row["airtime_sec"], study["airtime"], 86400)
        for key, row in roster(rows, days, channels, study["airtime"]).items()
    }
    return (
        study,
        {
            "schema": 1,
            "data_kind": study["data_kind"],
            "term": study["term"],
            "days": [days[0], days[-1]],
            "event_date": study["event"]["date"],
            "runs_that_match": matched,
            "match_check": match_check(study, path.parent, channels),
            "channels": {
                c: analyze_channel(c, days, counts, airtime, study["news_days"])
                for c in channels
            },
        },
        inputs,
    )


# ---- Page ----


def full_date(day):
    return f"{short_date(day)}, {day[:4]}"


def short_date(day):
    value = date.fromisoformat(day)
    return f"{value:%B} {value.day}"


def change_text(value):
    if value is None:
        return "not defined"
    text = f"{abs(value):.1f}%"
    return "0.0%" if text == "0.0%" else f"{'+' if value > 0 else '−'}{text}"


def nice_ceiling(value):
    if value <= 0:
        return 1
    scale = 1
    while value > 10 * scale:
        scale *= 10
    while value <= scale:
        scale /= 10
    return next(s * scale for s in (2, 4, 6, 8, 10) if value <= s * scale)


def chart(daily, term, developments):
    """Draw one bar per day. Percent positions keep the text readable on phones."""
    height, head, count = 150, 18, len(daily)
    top = nice_ceiling(max(day["per_hour"] for day in daily))
    marks = [
        f'<line class="grid" x1="0" x2="100%" y1="{y}" y2="{y}"/>'
        for y in (head, head + height / 2)
    ]
    for n, day in enumerate(daily):
        tall = height * day["per_hour"] / top
        left = 100 * n / count
        tip = (
            f"{short_date(day['day'])}: {day['per_hour']:.2f} an hour, {day['mentions']:,} "
            f"mentions in {day['airtime_sec'] / 3600:.1f} recorded hours"
        )
        marks.append(
            f'<g><title>{escape(tip)}</title><rect class="hit" x="{left:.3f}%" y="{head}" '
            f'width="{100 / count:.3f}%" height="{height}"/><rect class="bar" x="{left + 0.25:.3f}%" '
            f'y="{head + height - tall:.2f}" width="{100 / count - 0.5:.3f}%" height="{tall:.2f}" rx="1"/></g>'
        )
    marks.append(
        f'<line class="base" x1="0" x2="100%" y1="{head + height}" y2="{head + height}"/>'
    )
    marks.append(f'<line class="event" x1="50%" x2="50%" y1="0" y2="{head + height}"/>')
    index = {day["day"]: n for n, day in enumerate(daily)}
    for number, item in enumerate(developments, 1):
        if item["date"] in index:
            marks.append(
                f'<text x="{100 * (index[item["date"]] + 0.5) / count:.3f}%" y="12" '
                f'text-anchor="middle">{number}</text>'
            )
    middle = WINDOW_DAYS
    label = f"Daily mentions of {term} per recorded hour. The daily table has the counts and hours."
    return f"""<figure><figcaption>Mentions of “{escape(term)}” per recorded hour, by day. Top line: {top:g} an hour. The dark vertical line marks the event</figcaption>
<svg role="img" aria-label="{escape(label, quote=True)}" height="{head + height + 1}">{"".join(marks)}</svg>
<div class="halves"><span>Before · {short_date(daily[0]["day"])} to {full_date(daily[middle - 1]["day"])}</span>
<span>After · {short_date(daily[middle]["day"])} to {full_date(daily[-1]["day"])}</span></div></figure>"""


def table(caption, heads, rows):
    head = "".join(f'<th scope="col">{escape(h)}</th>' for h in heads)
    body = "".join(
        f'<tr><th scope="row">{escape(row[0])}</th>'
        + "".join(f"<td>{escape(cell)}</td>" for cell in row[1:])
        + "</tr>"
        for row in rows
    )
    return (
        f'<div class="study-table" tabindex="0" role="region" aria-label="{escape(caption, quote=True)}">'
        f"<table><caption>{escape(caption)}</caption><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>"
    )


def wording(outcome, term):
    return WORDING[outcome].format(term=term)


def main_result(result, term):
    text = wording(result["outcome"], term)
    if result["trend_before"]["already_falling"]:
        text += ", and mentions were already falling before the event"
    return text + "."


def about(per_hour):
    return f"{per_hour:.1f}" if per_hour >= 1 else f"{per_hour:.2f}"


def plain_change(value):
    """Name a change in words, keeping a decimal beside the 25% cutoff so rounding can't mislead."""
    size = abs(value)
    if size < 0.5:
        return "almost no change"
    amount = f"{size:.1f}" if 24.5 <= size < 25.5 else f"{size:.0f}"
    return f"a {'rise' if value > 0 else 'drop'} of about {amount}%"


def summary(name, result, term):
    """Explain one channel's result for a reader who has not seen the tables."""
    before, after, trend = result["before"], result["after"], result["trend_before"]
    first = (
        f"{name} said “{term}” about {about(before['per_hour'])} times per recorded hour in the four "
        f"weeks before the event, and about {about(after['per_hour'])} times per hour in the four weeks "
        "after it began."
    )
    if result["outcome"] == "too_few":
        text = f"{first} It was mentioned too rarely to tell whether anything really changed."
        return f"<p>{escape(text)}</p>"
    change = plain_change(result["percent_change"])
    first += (
        f" That is {change}. We only call it a change at 25% or more."
        if result["outcome"] == "no_change"
        else f" That is {change}."
    )
    start, end = (
        about(trend["first_half"]["per_hour"]),
        about(trend["second_half"]["per_hour"]),
    )
    moved = (
        f"from about {start} an hour in the first two weeks to {end} in the next two"
    )
    if trend["rising"]:
        lead = "Mentions were already climbing before the event."
        detail = f"They went {moved}. Starting from a busy stretch can make a later drop look bigger."
    elif trend["already_falling"]:
        lead = "Mentions were already falling before the event."
        detail = (
            f"They went {moved}. Some of the change may have been under way already."
        )
    else:
        lead = ""
        detail = f"Mentions were fairly steady before the event. They went {moved}."
    if trend["after_against_first_half"] is not None:
        detail += (
            " If we compare with only those first two weeks, the result is "
            f"{plain_change(trend['after_against_first_half'])}."
        )
    second = f"<p>{escape(detail)}</p>"
    if lead:
        second = (
            f'<p class="caution"><strong>{escape(lead)}</strong> {escape(detail)}</p>'
        )
    return f"<p>{escape(first)}</p>{second}"


def withheld_text(reasons):
    causes = {
        "low_airtime": "less than half the usual recorded time",
        "search_limit": "more mentions than the search can count",
    }
    parts = [
        f"{causes[r['reason']]} on {', '.join(short_date(d) for d in r['days'])}"
        for r in reasons
    ]
    return f"This channel had {'; and '.join(parts)}. No comparison is shown."


def check_rows(result):
    days = [short_date(d) for d in result["checks"]["peak_day"]["left_out"]]
    labels = {
        "first_day": "Leaving out each first day",
        "first_week": "Leaving out each first week",
        "peak_day": f"Leaving out each busiest day ({days[0]}, {days[1]})",
    }
    rows = [("Main result", result)] + [
        (labels[name], result["checks"][name]) for name in labels
    ]
    if result["without_news_days"]:
        rows.append(
            (
                "Leaving out the big news days before the event (added later)",
                result["without_news_days"],
            )
        )
    return [
        [
            label,
            f"{r['before']['per_hour']:.2f}",
            f"{r['after']['per_hour']:.2f}",
            change_text(r["percent_change"]),
            SHORT[r["outcome"]],
        ]
        for label, r in rows
    ]


def render_channel(name, result, study):
    term = study["term"]
    if result["outcome"] == "withheld":
        return f"""<section class="channel"><h2>{escape(name)}</h2>
<p class="finding">Result withheld.</p><p>{escape(withheld_text(result["withheld"]))}</p></section>"""
    before, after = result["before"], result["after"]
    differ = ""
    if result["checks_that_differ"]:
        names = {
            "first_day": "the first day of each period",
            "first_week": "the first week of each period",
            "peak_day": "the busiest day of each period",
        }
        found = "; ".join(
            f"without {names[n]}, it is “{wording(result['checks'][n]['outcome'], term)}”"
            for n in result["checks_that_differ"]
        )
        differ = f'<p class="caution"><strong>This result depends on which days are included.</strong> {escape(found[0].upper() + found[1:])}.</p>'
    context = (
        chart(result["context_daily"], study["context_term"], [])
        if result["context_daily"]
        else f"<p>The “{escape(study['context_term'])}” chart is withheld because a day reached the search limit.</p>"
    )
    totals = [
        [
            label,
            f"{m['mentions']:,}",
            f"{m['airtime_sec'] / 3600:,.1f}",
            f"{m['per_hour']:.2f}",
        ]
        for label, m in (("Before", before), ("After", after))
    ]
    daily = [
        [
            short_date(day["day"]),
            f"{day['mentions']:,}",
            f"{result['context_daily'][n]['mentions']:,}"
            if result["context_daily"]
            else "withheld",
            f"{day['airtime_sec'] / 3600:.1f}",
            f"{day['per_hour']:.2f}",
        ]
        for n, day in enumerate(result["daily"])
    ]
    return f"""<section class="channel"><h2>{escape(name)}</h2>
<p class="finding">{escape(main_result(result, term))}</p>
{summary(name, result, term)}
{differ}
<p>These numbers show how much mentions changed. They don’t show why.</p>
{chart(result["daily"], term, study["developments"])}
{table(f"Mentions of {term}, both periods", ["Period", "Mentions", "Recorded hours", "Per hour"], totals)}
{table("Does the result hold if we leave out some days?", ["Days used", "Before", "After", "Change", "Result"], check_rows(result))}
<details><summary>Weekly rates, daily counts and the “{escape(study["context_term"])}” chart</summary>
<p>The next chart shows when that subject took up airtime. It does not affect the result.</p>
{context}
{table("Weekly rates", ["Week starting", "Mentions", "Per hour"], [[short_date(w["start"]), f"{w['mentions']:,}", f"{w['per_hour']:.2f}"] for w in result["weeks"]])}
{table("Daily counts", ["Day", term, study["context_term"], "Recorded hours", f"{term} per hour"], daily)}
</details></section>"""


def check_sentence(study, result):
    summary = result["match_check"]
    if summary is None:
        return "The matches have not been checked yet, so this page is a draft."
    checked = sum(c["checked"] for c in summary.values())
    wrong = sum(c["wrong_or_unclear"] for c in summary.values())
    names = {c["id"]: c["name"] for c in study["channels"]}
    detail = "; ".join(
        f"{names[c]}, {s['wrong_or_unclear_by_window']['before']} before the event and "
        f"{s['wrong_or_unclear_by_window']['after']} after"
        for c, s in summary.items()
        if s["wrong_or_unclear"]
    )
    return (
        f"AI read a sample of {checked} transcript excerpts to confirm that “{study['term']}” meant "
        f"{study['story']}. It found {wrong} wrong or unclear{f' ({detail})' if detail else ''}. No person watched the video. The archive’s search tool did the counting, not AI."
        + (
            f" {study['match_check']['note']}"
            if study["match_check"].get("note")
            else ""
        )
    )


def day_list(days):
    names = [short_date(day) for day in days]
    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"


def news_days_sentence(study, result):
    """Say what each result becomes without the busiest news days before the event."""
    found = "; ".join(
        f"{c['name']}, {plain_change(r['without_news_days']['percent_change'])}"
        for c in study["channels"]
        if (r := result["channels"][c["id"]]).get("without_news_days")
        and r["without_news_days"]["percent_change"] is not None
    )
    return (
        f"We also tried leaving out {day_list(study['news_days'])}, the days around the biggest news before the event. "
        f"The results become: {found}. We chose those days after seeing the counts, and removed days only from "
        "the four weeks before, so treat this as a stress test and not a second result."
    )


def points(items):
    return "".join(
        f"<li><strong>{escape(i['title'])}</strong> {escape(i['text'])}</li>"
        for i in items
    )


def limitations(study, result):
    items = [dict(item) for item in study["limitations"]]
    for item in items:
        if item.pop("news_days", False):
            item["text"] += " " + news_days_sentence(study, result)
    main = f"<h3>The most serious</h3><ol>{points(items)}</ol><h3>Other limits</h3>"
    other = "".join(f"<li>{escape(text)}</li>" for text in limits(study, result))
    return f"{main if items else ''}<ul>{other}</ul>"


def challenges(study):
    if not study["challenges"]:
        return ""
    return (
        "<h2>How to challenge this</h2>"
        "<p>We want people to test this work and tell us what we got wrong. Here are good places to start.</p>"
        f"<ol>{points(study['challenges'])}</ol>"
        f'<p>The data, rules and calculations are in our <a href="{REPOSITORY}">public repository</a>. '
        f'If you find a problem or a better explanation, <a href="{REPOSITORY}/issues">open an issue</a>. '
        "We will list any corrections we make.</p>"
    )


def limits(study, result):
    event, term = study["event"]["name"], study["term"]
    names = ", ".join(c["name"] for c in study["channels"])
    return [
        f"This counts how often “{term}” was spoken. A passing mention counts the same as a full report, and a segment that never says it is not counted.",
        f"It covers only {names}. It does not measure articles, other news media or what viewers noticed.",
        "Recorded hours are the archive tool’s own airtime figures. It doesn’t say what they include, they are well under 24 hours a day, and we could not confirm that they use the same day clock as the counts.",
        "Repeat broadcasts may be counted again. Transcripts contain errors, and some hours may be missing.",
        f"Mentions that blame {event} for burying the story count too. The search can’t reliably separate them.",
        f"{event} was chosen by someone who already knew this story’s history, so the result is exploratory.",
        "The numbers don’t show why mentions changed, or whether anyone intended a distraction.",
        "The 25% line is a judgment call, not a statistical test.",
        check_sentence(study, result),
        "We did not check for mentions the transcripts missed.",
        *(
            [
                "An AI system, Claude, helped design this study, wrote the programs, collected the counts and checked the work. A person approved the rules. No independent person has reviewed it.",
                "Some things changed after we saw the counts, and we list them below. Outsiders can’t confirm the order, because the rules were not public before the search.",
                "The name Dog the Wag may suggest we expected to find a distraction. Judge the evidence, not the name.",
            ]
            if study["data_kind"] == "observed"
            else []
        ),
    ]


def link(item, label):
    text = escape(item[label])
    return (
        f'<a href="{escape(item["url"], quote=True)}">{text}</a>'
        if item.get("url")
        else text
    )


def render(study, result, report, release=False):
    synthetic = study["data_kind"] == "synthetic"
    developments = "".join(
        f"<li>{escape(d.get('when') or short_date(d['date']))}: {link(d, 'label')}"
        + (" (just before our first period)" if d["date"] < result["days"][0] else "")
        + "</li>"
        for d in study["developments"]
    )
    files = "".join(
        f"<li>{escape(name)}<code>{sha}</code></li>"
        for name, sha in report["input_sha256"].items()
    )
    template = Path(__file__).with_name("tv_comparison_template.html")
    template = template.read_text(encoding="utf-8")
    return Template(template).substitute(
        **{k: escape(str(v)) for k, v in validated_brand().items()},
        kind=study["data_kind"],
        banner="Made-up data. The channels, names and numbers are fictional and only test the software."
        if synthetic
        else "Exploratory study. No independent person has reviewed it yet."
        if release
        else "Local preview, not for publication.",
        heading=escape(
            f"Did TV news mention {study['term']} less often after {study['event']['name']} began?"
        ),
        event=link(study["event"], "name"),
        event_date=full_date(study["event"]["date"]),
        before_note=escape(study["event"].get("before_note", "")),
        event_note=escape(study["event"].get("note", "")),
        source=link(study["source"], "name"),
        credit=escape(study["source"]["credit"])
        + "".join(f" {link(c, 'name')}." for c in study["source"].get("credits", [])),
        collected=full_date(study["runs"][0]["started_at"][:10]),
        channels="\n".join(
            render_channel(c["name"], result["channels"][c["id"]], study)
            for c in study["channels"]
        ),
        developments=developments,
        changes="<h2>Changed after the counts were seen</h2><ul>"
        + "".join(f"<li>{escape(text)}</li>" for text in study["changes_after_counts"])
        + "</ul>"
        if study["changes_after_counts"]
        else "",
        limits=limitations(study, result),
        challenges=challenges(study),
        command=escape(report["command"]),
        result_sha=report["result_sha256"],
        files=files,
    )


def build(path, release=False):
    study, result, inputs = analyze(path)
    report = {
        "schema": 1,
        "purpose": "public release"
        if release
        else "local review only, not for publication",
        "command": shlex.join(
            [
                "python3",
                "-B",
                display_name(Path(__file__)),
                "--study",
                display_name(path),
            ]
            + (
                ["--release", "--output-dir", "build"]
                if release
                else ["--output-dir", ".agent-artifacts/tv-comparison"]
            )
        ),
        "input_sha256": input_hashes(inputs),
        "result_sha256": digest(canonical(result)),
        "result": result,
    }
    page = render(study, result, report, release)
    report["html_sha256"] = digest(page)
    return {
        "tv-comparison.html": page.encode("utf-8"),
        "tv-comparison.json": encode_json(report),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=Path, required=True, help="TV study JSON")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument(
        "--release", action="store_true", help="leave out the preview banner"
    )
    args = parser.parse_args()
    try:
        output = scratch_output(args.output_dir)
        files = build(args.study, args.release)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(
            str(error) if isinstance(error, (OSError, ValueError)) else repr(error)
        )
    output.mkdir(parents=True, exist_ok=True)
    for name, raw in files.items():
        (output / name).write_bytes(raw)
    print(output / "tv-comparison.html")


if __name__ == "__main__":
    main()
