# Did TV news mention Epstein less often after Operation Epic Fury began?

**Yes, on all three channels we checked. We can't say why, or whether the drop is unusual.**

Operation Epic Fury, a U.S. military operation against Iran, began on February 28, 2026. We compared how often CNN, Fox News and MSNBC (now MS NOW) said "Epstein" in the four weeks before with the four weeks from that day.

## Result

Mentions per recorded hour of TV:

| Channel | Before | After | Change |
|---|---:|---:|---:|
| CNN | 20.3 | 1.7 | 92% drop |
| Fox News | 6.5 | 1.4 | 79% drop |
| MSNBC | 37.1 | 9.5 | 74% drop |

**The starting point matters, most of all for Fox News.** Mentions jumped in the last days before the operation, around the Clinton depositions. A busy start makes a later drop look bigger. Here is how each drop changes with a different starting point:

| Channel | Main result | Compared with only the first two weeks | Leaving out five big news days before the event* |
|---|---:|---:|---:|
| CNN | 92% | 90% | 89% |
| Fox News | 79% | 37% | 27% |
| MSNBC | 74% | 73% | 71% |

*February 19, 20, 25, 26 and 27. We chose these after seeing the counts and removed days only from the "before" period, so treat this as a stress test.

For the charts, download [result.html](result.html) and open it in a browser.

## Limitations

The most serious:

1. **We have nothing to compare this with yet.** Many stories probably lose airtime when a war begins, and most fade in time anyway. Until we measure other events and ordinary dates the same way, we can't say whether these drops are unusual.
2. **We started from a busy stretch,** as the table above shows.
3. **There may have been less Epstein news afterward.** We don't measure how much news the story produced. We can't tell "TV paid less attention" apart from "less happened".
4. **The war may not explain all of it.** By the fourth week, mentions of Iran had fallen by about half or more from their first-week level, yet mentions of Epstein had not returned to their earlier level. The story may have been cooling on its own.

Other limits:

- **Mentions aren't coverage.** A passing mention counts the same as a full report. Repeat broadcasts may count twice.
- **We rely on one archive.** It doesn't say what its recorded hours include, and we did not check for mentions its transcripts missed.
- **Three cable channels only.** This doesn't cover articles, other news media or what viewers noticed.
- **We picked this event knowing the story's history,** so the study is exploratory.
- **The operation began at 1:15 a.m. Eastern,** but the archive's day starts at 3 a.m. The first 1 hour 45 minutes count as "before".
- **AI did most of the work,** including checking it. A person approved the rules. No independent person has reviewed it.
- **Some things changed after we saw the counts.** They are [listed in the rules](RULES.md#changes-after-approval). Outsiders can't confirm the order.
- **Our name may suggest an answer.** Judge the evidence, not the name.

## How to challenge this

- **Check our math.** Open [daily.csv](daily.csv) in a spreadsheet. For each channel and period, divide total mentions by total recorded hours.
- **Repeat our search** using [our method](../../methods/tv-mentions.md). Do your counts match?
- **Change our choices.** Try other dates, a cutoff other than 25%, or another search word.
- **Offer another explanation.** What else changed around February 28? What evidence would tell your explanation apart from ours?
- **Look for a similar drop.** Pick a story and a date with no major event. If its mentions fall just as much, that weakens the idea that this drop was unusual.

[Open an issue](https://github.com/untwist/dog-the-wag-research/issues/new/choose) to tell us what you find.

## Did the search find the right Epstein?

Mostly. AI read 300 short transcript excerpts, 50 from each period on each channel. Six were wrong, all on Fox News after the operation began. They appear to refer to a commentator, Julian Epstein. Counting him makes the Fox News drop look slightly smaller.

## Files

| File | What it holds |
|---|---|
| [daily.csv](daily.csv) | Mentions of "Epstein" and "Iran", and recorded hours, for each channel and day |
| [RULES.md](RULES.md) | The full rules and every later change |
| [result.html](result.html), [result.json](result.json) | The full page, and every calculated figure |
| [data/study.json](data/study.json) | Dates, sources, search times and page text |
| [data/tv_run_1.csv](data/tv_run_1.csv), [data/tv_run_2.csv](data/tv_run_2.csv) | Daily counts from two searches an hour apart. They are identical |
| [data/tv_airtime.csv](data/tv_airtime.csv) | Recorded seconds for each channel and day |
| [data/tv_excerpts_checked.csv](data/tv_excerpts_checked.csv) | Which excerpts were checked, and the verdict on each |

## Sources

Counts were collected on December 30, 2026 from the [Television News Explorer](https://tvnewsexplorer.gdeltproject.org/), run by the [GDELT Project](https://www.gdeltproject.org/) using the [Internet Archive's TV News Archive](https://archive.org/details/tv).
