# Epstein mentions on TV news before and after Operation Epic Fury · Rules

**Status: approved by the project owner on 30 December 2026,** before any search for "Epstein" was run. Outsiders can't confirm that order, because these rules were not public at the time. For future studies, we aim to publish the rules first.

This is the approved text with later changes [listed at the end](#changes-after-approval). For this public copy we removed names, a section about internal planning, and links to private files.

## Question

Did CNN, Fox News and MSNBC (now MS NOW) mention Epstein less often in the four weeks from the start of Operation Epic Fury than in the four weeks before it?

## Source

The [Television News Explorer](https://tvnewsexplorer.gdeltproject.org/), which searches transcripts in the Internet Archive's TV News Archive. Our [method](../../methods/tv-mentions.md) covers how to use it and its limits. GDELT's [terms](https://gdeltproject.org/about.html) allow republishing its datasets with a citation and a link. They don't name this tool specifically. The page credits both organizations and links to them.

## Dates

| Window | Archive days, inclusive | Same period in Eastern Time |
|---|---|---|
| Before | January 31 to February 27, 2026 | 3 a.m. January 31 to 3 a.m. February 28 |
| After | February 28 to March 27, 2026 | 3 a.m. February 28 to 3 a.m. March 28 |

- Every day counts, weekends included. Each window is 28 days with four of each weekday.
- The archive's days start at 3 a.m. Eastern (midnight Pacific). The page says so. *Corrected after approval, see below.*
- [The operation began on February 28](https://www.centcom.mil/MEDIA/PUBLIC-RELEASES/Article/4418396/us-forces-launch-operation-epic-fury/). The evening of February 27, right after Bill Clinton's deposition, falls in the before window. [The first strikes came at 1:15 a.m. Eastern](https://www.dvidshub.net/news/printable/559169), so the first 1 hour 45 minutes also count as before. The page says so.
- The chart marks the Epstein developments listed in the [study settings](data/study.json).

## What gets counted

- **Search word:** `Epstein`, in spoken transcripts. In tests with neutral words, the tool ignored capital letters and included possessives, so this should also match "Epstein's".
- **Unit:** one spoken mention, as shown in the tool's daily counts. Ten mentions in one segment count as ten.
- **Not counted:** segments about the story that never say "Epstein".
- **Main measure:** mentions per recorded hour. Add up a window's mentions and divide by its recorded hours from the tool's own airtime files. This matters because each channel has 3% to 14% more recorded time in the after window.

No AI model labels or counts anything in this version. AI only checks a sample of the matches, and the page says so.

## Collecting the numbers

1. Search each channel one week at a time. If a search reaches the 5,000-mention limit, split it into single days. If a single day reaches the limit, withhold that channel's result.
2. Run every search twice, at least an hour apart. If any daily count differs, run a third. Use the values only if two complete runs match. Otherwise stop and report it.
3. Fetch the airtime files again and compare them with [the saved copy](data/tv_airtime.csv). Report any change.
4. Save the daily counts, search settings and retrieval times in the repository.
5. Use the daily counts throughout. Don't mix them with the tool's clip lists, which are timed in UTC.

**Missing recordings.** If any day has less than half of a channel's median recorded time, withhold that channel's result. No day is that low now. The lowest is about 70%, on CNN.

## The comparison

Channels stay separate and are never averaged. For each one, the page shows:

1. **Main result:** mentions per recorded hour, before and after, with the percent change.
2. **Beside it:** total mentions and recorded hours for each window.
3. **The trend:** a daily chart, and rates for each of the eight weeks.
4. **Context:** the same chart for `Iran`, to show when war coverage took up airtime. It does not affect the result.

**Words for the main result,** fixed now:

| Wording | Used when |
|---|---|
| Mentioned Epstein less often | The after rate is at least 25% below the before rate |
| Mentioned Epstein more often | The after rate is at least 25% above the before rate |
| No clear change | Anything in between |
| Too few mentions to say | Fewer than 100 mentions in the before window. Counts are still shown |

The 25% and 100-mention lines are judgment calls, not statistical tests. For scale, the neutral word "people" moved by 5% to 11% between the same two windows.

**The trend before the operation.** The page states next to the main result how the rate changed from the first two weeks (January 31 to February 13) to the next two (February 14 to 27). If it fell by 25% or more, the main result must say in the same sentence that mentions were already falling.

**Three checks, always shown.** The page repeats the main result:

1. leaving out January 31 and February 28, the first day of each window
2. leaving out the first week of each window
3. leaving out the single day with the highest rate in each window, since one big news day can drive the total

If a check changes the wording, the page says so next to the main result.

## Checking the matches

The search does the counting. This check only confirms that "Epstein" means Jeffrey Epstein or his case, not someone else with that name. It uses transcript text, so nobody watches video.

- Claude reads 300 short transcript excerpts: 50 from each window on each channel, or all of them if there are fewer. They come from randomly chosen hours, using a recorded random seed.
- Claude marks each one as right, wrong or unclear. The project owner sees only the wrong and unclear ones, as text.
- Any still unclear count as wrong. If more than 10% are wrong on any channel, stop and fix the search before publishing.

This check can find false matches. It can't find mentions the transcripts missed.

## What the page must say

- It counts how often a name was spoken. A passing mention counts the same as a full report.
- It measures three cable channels, not articles, other news media or what viewers noticed.
- Repeat broadcasts may be counted again. The transcripts contain errors, and some hours may be missing.
- Mentions that blame the war for burying the Epstein story count too. The tool can't reliably separate them, because it seems to find two words together only when they are spoken close to each other.
- The operation was chosen by someone who already knew this story's history, so the result is exploratory.
- The numbers don't show why mentions changed or whether anyone intended a distraction.
- AI checked a sample of transcript excerpts, with the number found wrong. No person watched the video.

## Changes after approval

Any change is added here with its date and reason, and whether Epstein counts had been seen. A change made after they were seen is also disclosed on the page.

- **30 December 2026, after the first search run: the start of each day.** These rules first said the archive's days follow UTC. They start at 3 a.m. Eastern. On 20 days compared for CNN and Fox News, the daily counts then matched the individual clips exactly. The project owner approved the correction. The same daily totals are used, so no count changed. Of the 300 checked excerpts, 11 had been drawn from the wrong window and were replaced. Whether the recorded-hours files use the same clock is not confirmed. If they don't, each window's hours would shift by about 1%.
- **30 December 2026, after the first search run: errors by window.** The page now also shows how many checked excerpts were wrong in each window. All six wrong excerpts were on Fox News in the after window, and appear to refer to the commentator Julian Epstein. No count, cutoff or result wording changed.
- **30 December 2026, after the first search run: the starting point.** An independent AI review found that the before window ended on a news spike around the Clinton depositions. The last three days hold 54% of Fox News's before mentions, 27% of CNN's and 17% of MSNBC's. The page now also compares the after rate with only the first two weeks, and says when mentions were rising. The main result and its cutoffs are unchanged.
- **30 December 2026, after the first search run: wording.** The page now states the 1:15 a.m. start, what is unknown about recorded hours, and earlier that the numbers don't show why. If mentions were already falling, it says so even when there are too few to compare, as these rules always required.
- **30 December 2026, at the project owner's request: plain English.** Each channel's opening was rewritten for a general reader. No figure, cutoff or result label changed.
- **30 December 2026, at the project owner's request: limitations and challenges.** The page gained a fuller limitations section and a "How to challenge this" section. It also shows the result without February 19, 20, 25, 26 and 27, which were chosen after the counts were seen. Fox News's drop is then 27%, not 79%. The main result and its cutoffs are unchanged.

**Excerpt sample.** The random seed was `epic-fury-2026-12-30`, and `epic-fury-2026-12-30-replacements` for the 11 replaced excerpts. Hours were visited in random order, keeping at most five excerpts from each.
