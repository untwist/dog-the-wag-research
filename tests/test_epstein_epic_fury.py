"""Recalculate the Epic Fury result from the saved files, without the tool's own arithmetic."""

import csv
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import tv_comparison as tv  # noqa: E402

FOLDER = ROOT / "studies/epstein-epic-fury/data"
STUDY = json.loads((FOLDER / "study.json").read_text(encoding="utf-8"))


def rows(name):
    with (FOLDER / name).open(encoding="utf-8", newline="") as lines:
        return list(csv.DictReader(lines))


@unittest.skipUnless(len(STUDY["runs"]) >= 2, "two search runs are not saved yet")
class Result(unittest.TestCase):
    def test_every_published_figure_can_be_recalculated(self):
        result = tv.analyze(FOLDER / "study.json")[1]["channels"]
        hours = {
            (r["day"], r["channel"]): int(r["airtime_sec"]) / 3600
            for r in rows("tv_airtime.csv")
        }
        counts = rows(STUDY["runs"][0]["counts"])
        for channel, found in result.items():
            days = sorted(
                (r["day"], int(r["story_mentions"]), hours[r["day"], channel])
                for r in counts
                if r["channel"] == channel
            )
            before = [d for d in days if d[0] <= "2026-02-27"]
            after = [d for d in days if d[0] >= "2026-02-28"]
            self.assertEqual((len(before), len(after)), (28, 28))

            def rate(part):
                return sum(d[1] for d in part) / sum(d[2] for d in part)

            def without_busiest(part):
                return sorted(part, key=lambda d: d[1] / d[2])[:-1]

            pairs = {
                "main": (before, after, found),
                "first_day": (before[1:], after[1:], found["checks"]["first_day"]),
                "first_week": (before[7:], after[7:], found["checks"]["first_week"]),
                "peak_day": (
                    without_busiest(before),
                    without_busiest(after),
                    found["checks"]["peak_day"],
                ),
            }
            for name, (first, second, shown) in pairs.items():
                with self.subTest(channel=channel, check=name):
                    self.assertAlmostEqual(shown["before"]["per_hour"], rate(first))
                    self.assertAlmostEqual(shown["after"]["per_hour"], rate(second))
                    change = 100 * (rate(second) / rate(first) - 1)
                    self.assertAlmostEqual(shown["percent_change"], change)
            trend = 100 * (rate(before[14:]) / rate(before[:14]) - 1)
            self.assertAlmostEqual(found["trend_before"]["percent_change"], trend)

    def test_figures_quoted_in_the_limitations(self):
        result = tv.analyze(FOLDER / "study.json")[1]["channels"]
        for channel, change in (("CNN", -89), ("FOXNEWS", -27), ("MSNBC", -71)):
            with self.subTest(channel=channel):
                found = result[channel]
                shown = found["without_news_days"]["percent_change"]
                self.assertEqual(round(shown), change)
                iran = [
                    sum(d["mentions"] for d in days)
                    / sum(d["airtime_sec"] for d in days)
                    for days in (
                        found["context_daily"][28:35],
                        found["context_daily"][49:],
                    )
                ]
                self.assertLess(iran[1] / iran[0], 0.53)
                weeks = [w["per_hour"] for w in found["weeks"]]
                self.assertLess(weeks[7], min(weeks[:4]))

    def test_the_published_files_match_a_fresh_build(self):
        built = tv.build(FOLDER / "study.json", release=True)
        for name, kind in (("result.html", "html"), ("result.json", "json")):
            with self.subTest(name=name):
                saved = (FOLDER.parent / name).read_bytes()
                self.assertEqual(saved, built[f"tv-comparison.{kind}"])

    def test_the_first_two_runs_are_identical(self):
        first, second = (rows(run["counts"]) for run in STUDY["runs"][:2])
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
