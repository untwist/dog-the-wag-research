# How we measure TV mentions

## The idea

Count how many times a channel says a name. Divide by the hours of TV the archive recorded. Compare the four weeks before an event with the four weeks from the day it began.

We use a rate because the archive records more hours in some weeks than others. More recorded hours would mean more mentions even if nothing changed.

## The source

The [Television News Explorer](https://tvnewsexplorer.gdeltproject.org/) searches transcripts in the Internet Archive's TV News Archive. It counts the mentions. We don't.

## Repeating our search

1. Choose the spoken-word (transcript) search.
2. Search one word at a time, for one week at a time, on the channels in the study.
3. Look at the daily counts. A search stops at 5,000 mentions per channel. If you reach that, search single days.
4. Compare with the study's `daily.csv`.

Things that can trip you up:

- **The archive's days start at 3 a.m. Eastern** (midnight Pacific). We confirmed this for CNN and Fox News by matching daily counts with individual clips on 20 days. We didn't check MSNBC.
- **Lists of single clips use UTC times,** so they won't line up with the daily counts by date.
- **The site limits how many requests it accepts.** Go slowly.

We collected the counts with a short script. We don't publish it, because the site's terms don't say whether automated searches are welcome, and many people running it could strain a free service.

## Our safeguards

- **Two searches.** We search everything twice, at least an hour apart. The counts must match.
- **Reading a sample.** AI reads up to 50 transcript excerpts from each period on each channel, to confirm the word means the right person. If more than 10% are wrong on a channel, we stop.
- **Leaving out days.** We repeat the comparison without the first day, the first week and the busiest day of each period.
- **Missing recordings.** We withhold a channel's result if any day has less than half its usual recorded time.

## What the words mean

| Wording | Used when |
|---|---|
| Less often | The rate fell by 25% or more |
| More often | The rate rose by 25% or more |
| No clear change | Anything in between |
| Too few mentions to say | Fewer than 100 mentions in the four weeks before |

These lines are judgment calls, not statistical tests. For scale, the everyday word "people" moved by 5% to 11% between the two periods in our first study.

## What this can't measure

- How long or how serious a report was. A passing mention counts the same as a full story.
- Reports that never say the word.
- What viewers noticed or believed.
- Why coverage changed.
- Mentions the transcripts missed. Repeat broadcasts may be counted again.
