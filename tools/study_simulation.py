"""Estimate what the 90-story study could detect, using made-up data only.

    python3 study_simulation.py [--runs 1000] [--seed 1]

Each run invents which stories fell and passes them to the calculator's own
share, relabeling and headline steps. A few runs also invent every daily count
and go through the whole calculator, to confirm that both routes agree.

Assumptions: every story falls or not by the same chance, and the chance for
ordinary stories (40%) is a guess. Channels cover the same news, so each story's
falling, and its being unmeasurable, are linked across channels by normal scores
with the given correlation. Stories from the same weeks may also move together, so
the table is shown with no such link and with a fairly strong one.
"""

import argparse
import json
import random
from itertools import product
from math import sqrt
from pathlib import Path
from statistics import NormalDist, fmean, stdev

from study_calculator import (
    SAMPLE,
    calculate,
    headline,
    read_design,
    share_that_fell,
    source_result,
    window_days,
)

STUDY = Path(__file__).resolve().parents[1] / "studies" / "ten-military-events" / "data"
CHANNELS = ("CNN", "FOXNEWS", "MSNBC")
ORDINARY_FALL = 0.40
EVENT_FALL = (0.40, 0.65, 0.80)
UNMEASURABLE = (1 / 5, 1 / 3)
DATE_LINK = (0.0, 0.4)  # Correlation between the scores of one date's stories.
CORRELATION = {"independent": 0.0, "moderate": 0.5, "strong": 0.9}


def read_real_design():
    ordinary = json.loads((STUDY / "ordinary_dates.json").read_text(encoding="utf-8"))
    return {
        "ordinary_dates": ordinary["ordinary_dates"],
        "stories": json.loads((STUDY / "stories.json").read_text(encoding="utf-8")),
    }


def scores(rng, correlation):
    """One normal score for each channel, correlated as given."""
    shared = rng.gauss(0, 1) * sqrt(correlation)
    own = sqrt(1 - correlation)
    return [shared + own * rng.gauss(0, 1) for _ in CHANNELS]


def invent_outcomes(
    rng, groups, stories, event_fall, unmeasurable, correlation, date_link=0.0
):
    """Return {channel: {date: [outcome of each story]}}."""
    found = {c: {d: [] for d in stories} for c in CHANNELS}
    missing_below = NormalDist().inv_cdf(unmeasurable)
    for day0, day_stories in stories.items():
        fall_below = NormalDist().inv_cdf(
            event_fall if day0 in groups else ORDINARY_FALL
        )
        weeks = scores(rng, correlation)
        for _ in day_stories:
            story = scores(rng, correlation)
            missing = scores(rng, correlation)
            for channel, w, s, m in zip(CHANNELS, weeks, story, missing):
                fell = sqrt(date_link) * w + sqrt(1 - date_link) * s < fall_below
                found[channel][day0].append(
                    "withheld"
                    if m < missing_below
                    else "fell"
                    if fell
                    else "no_clear_change"
                )
    return found


def judge(groups, outcomes):
    """Run invented outcomes through the calculator's own steps."""
    sources = {
        channel: source_result(
            groups, {d: share_that_fell(found) for d, found in dates.items()}
        )
        for channel, dates in outcomes.items()
    }
    return sources, headline(sources)


def invent_counts(rng, design, stories, outcomes):
    """Invent daily counts that should lead to these outcomes."""
    # Mentions a day before and after Day 0.
    levels = {
        "fell": ((8, 12), (3, 6)),
        "no_clear_change": ((8, 12), (8, 12)),
        "withheld": ((0, 2), (0, 2)),
    }
    totals, counts, checks = [], [], []
    for day0, day_stories in stories.items():
        days = window_days(day0)
        for channel in CHANNELS:
            daily = {day: rng.randint(34000, 38000) for day in days}
            totals.append({"date": day0, "source": channel, "daily": daily})
        for n, (search, _) in enumerate(day_stories):
            samples = []
            for channel in CHANNELS:
                before, after = levels[outcomes[channel][day0][n]]
                daily = {
                    day: rng.randint(*(before if i < 28 else after))
                    for i, day in enumerate(days)
                }
                counts.append(
                    {
                        "date": day0,
                        "search": search,
                        "source": channel,
                        "daily": daily,
                        "capped_days": [],
                    }
                )
                for window, half in (("before", days[:28]), ("after", days[28:])):
                    available = sum(daily[day] for day in half)
                    samples.append(
                        {
                            "source": channel,
                            "window": window,
                            "available": available,
                            "right": min(SAMPLE["tv"], available),
                            "wrong": 0,
                            "unclear": 0,
                        }
                    )
            checks.append({"date": day0, "search": search, "samples": samples})
    return {
        "schema": 1,
        "data_kind": "synthetic",
        "design": design,
        "tv": {
            "channels": list(CHANNELS),
            "totals": totals,
            "counts": counts,
            "checks": checks,
        },
        "articles": None,
    }


def check_shortcut(rng, design, runs):
    """Confirm that whole-calculator runs match the shortcut. Returns the number run."""
    groups, stories = read_design(design)
    for _ in range(runs):
        outcomes = invent_outcomes(rng, groups, stories, 0.8, 0.2, 0.5)
        sources, top = judge(groups, outcomes)
        result = calculate(invent_counts(rng, design, stories, outcomes))["tv"]
        same = result["headline"] == top and all(
            result["sources"][c][key] == value
            for c, source in sources.items()
            for key, value in source.items()
        )
        if not same:
            raise RuntimeError("The shortcut and the whole calculator disagree")
    return runs


def simulate(seed, runs):
    """Return one row for each date link, share of unmeasurable stories and effect.

    Every value is (chance of a clear result, standard error).
    """
    rng = random.Random(seed)
    groups, stories = read_design(read_real_design())
    table = []
    for date_link, unmeasurable, event_fall in product(
        DATE_LINK, UNMEASURABLE, EVENT_FALL
    ):
        row = {
            "date_link": date_link,
            "unmeasurable": unmeasurable,
            "event_fall": event_fall,
        }
        single = []
        for name, correlation in CORRELATION.items():
            clear = []
            for _ in range(runs):
                outcomes = invent_outcomes(
                    rng,
                    groups,
                    stories,
                    event_fall,
                    unmeasurable,
                    correlation,
                    date_link,
                )
                sources, top = judge(groups, outcomes)
                # Three linked channels in a run are not three separate runs.
                single.append(fmean(s["clear"] for s in sources.values()))
                clear.append(float(top["clear"]))
            row[name] = estimate(clear)
        table.append(row | {"single": estimate(single)})
    return table


def estimate(values):
    return fmean(values), stdev(values) / sqrt(len(values))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--runs", type=int, default=1000, help="for each cell")
    parser.add_argument("--seed", type=int, default=1)
    options = parser.parse_args()
    if options.runs < 2:
        parser.error("--runs must be at least 2")
    checked = check_shortcut(random.Random(options.seed), read_real_design(), 5)
    print("MADE-UP DATA. How often each result comes out clear, plus or minus one")
    print(
        f"standard error. {options.runs} runs per headline cell, seed {options.seed}."
    )
    print(f"{checked} runs through the whole calculator matched.\n")
    names = ["single", *CORRELATION]
    heads = ["one channel", *(f"headline, {n}" for n in CORRELATION)]
    print(
        "date link  unmeasurable  events fall  " + "  ".join(f"{h:>21}" for h in heads)
    )
    for row in simulate(options.seed, options.runs):
        cells = (f"{100 * row[n][0]:.1f}% ± {100 * row[n][1]:.1f}" for n in names)
        print(
            f"{row['date_link']:>9}  {row['unmeasurable']:>12.0%}  {row['event_fall']:>11.0%}  "
            + "  ".join(f"{c:>21}" for c in cells)
        )


if __name__ == "__main__":
    main()
