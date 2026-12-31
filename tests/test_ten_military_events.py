"""Check the plan's dates, stories and article check without the tools' own arithmetic."""

import json
import re
import sys
import unittest
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import draw_dates  # noqa: E402
import study_calculator  # noqa: E402
import study_simulation  # noqa: E402
from federal_holidays import is_federal_holiday  # noqa: E402

FOLDER = ROOT / "studies/ten-military-events"
LOCKED = "90632528d5ec96c7391f114535ea67a1afe1cad4509c4690a68bf5f9456b4002"


def load(name):
    return json.loads((FOLDER / "data" / name).read_text(encoding="utf-8"))


ORDINARY = load("ordinary_dates.json")["ordinary_dates"]


class Plan(unittest.TestCase):
    def test_the_draw_can_be_repeated(self):
        drawn = {
            str(e): [str(d) for d in days] for e, days in draw_dates.draw().items()
        }
        self.assertEqual(drawn, ORDINARY)

    def test_measured_weeks_never_overlap(self):
        days = sorted(
            date.fromisoformat(d) for e in ORDINARY for d in (e, *ORDINARY[e])
        )
        self.assertEqual(len(days), 30)
        for one, two in zip(days, days[1:]):
            self.assertGreaterEqual((two - one).days, 56)

    def test_the_stories_are_the_locked_ones(self):
        raw = (FOLDER / "data/stories.json").read_bytes()
        self.assertEqual(sha256(raw).hexdigest(), LOCKED)
        page = (FOLDER / "STORIES.md").read_text(encoding="utf-8")
        rows = [r for r in page.splitlines() if re.match(r"\| \w+ \d+, \d{4} \|", r)]
        phrases = [s["search"] for r in json.loads(raw) for s in r["stories"]]
        self.assertEqual(len(rows), 90)
        self.assertEqual(sorted(r.split(" | ")[2] for r in rows), sorted(phrases))

    def test_the_article_check_can_be_recalculated(self):
        first, followup = (
            load("article_coverage.json"),
            load("article_coverage_followup.json"),
        )
        for result, excuse, expected in ((first, False, 6), (followup, True, 8)):
            usable = {}
            for day0, found in first["dates"].items():
                start = date.fromisoformat(day0) - timedelta(days=28)
                counts = found["daily_totals"]
                low = [
                    n
                    for n, count in enumerate(counts)
                    if count == 0
                    or 2 * count < median(counts[n % 7 :: 7])
                    and not (excuse and is_federal_holiday(start + timedelta(days=n)))
                ]
                before, after = sum(counts[:28]), sum(counts[28:])
                usable[day0] = (
                    len(found["outlet_names"]) >= 10
                    and not low
                    and abs(after - before) <= before / 4
                )
                self.assertEqual(usable[day0], result["dates"][day0]["usable"], day0)
            events = [
                e for e in ORDINARY if usable[e] and any(usable[d] for d in ORDINARY[e])
            ]
            self.assertEqual(len(events), expected)
            self.assertEqual(sorted(events), result["verdict"]["events_usable"])

    def test_the_calculator_reads_the_plan(self):
        groups, stories = study_calculator.read_design(
            study_simulation.read_real_design()
        )
        self.assertEqual((len(groups), sum(map(len, stories.values()))), (10, 90))


if __name__ == "__main__":
    unittest.main()
