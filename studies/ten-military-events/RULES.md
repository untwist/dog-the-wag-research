# Rules for the study of ten military events

**Status: fixed before any story was counted.** The project's owner approved these rules on December 30, 2026. Later changes are [listed at the end](#changes-so-far). [Plain-English version](README.md).

## What we had already seen

Before publishing these rules, we had seen:

- the counts in our [first study](../epstein-epic-fury/), of "Epstein" from January 31 to March 27, 2026
- how many hours of TV the archive recorded each day
- how many articles Media Cloud holds each day, for the outlets in this study
- TV counts for everyday words and phrases, such as "weather" and "right now", used to test the tools

**We had not seen a TV or article count for any of the 90 stories during the weeks this study measures.** One story here is the Epstein files, with a measured period that ends on January 30, 2026, the day before the first study's counts begin.

Outsiders can't confirm what we did in private. They can confirm that this page was public before any results.

## Events

1. Start with the letters presidents send Congress after putting U.S. forces into hostilities, from [NYU Law's War Powers database](https://warpowers.lawandsecurity.org/), June 2009 through 2026. It codes 36 letters as hostilities or imminent hostilities.
2. Keep a letter only if no other such letter came less than 56 days before it. That leaves 16.
3. Take the first in each calendar year. That leaves 10. The other six are held back: June 2021, October 2023, June 2025, September 2025, the 2026 Iran operation and June 2026. All but the Iran operation, which we have already studied, could later test whether a result holds up.
4. **Day 0** is the date, in Eastern Time, when the U.S. government first announced that the strikes had begun.

| Day 0 | Event |
|---|---|
| March 19, 2011 | [Libya air campaign](https://warpowers.lawandsecurity.org/reports/20110321a) |
| August 8, 2014 | [Airstrikes in Iraq](https://warpowers.lawandsecurity.org/reports/20140808a) |
| October 12, 2016 | [Strikes on Yemen radar sites](https://warpowers.lawandsecurity.org/reports/20161014a) |
| April 6, 2017 | [Shayrat airfield strike, Syria](https://warpowers.lawandsecurity.org/reports/20170408a) |
| April 13, 2018 | [Strikes on Syrian chemical weapons sites](https://warpowers.lawandsecurity.org/reports/20180415a) |
| February 25, 2021 | [Strike in eastern Syria](https://warpowers.lawandsecurity.org/reports/20210227a) |
| August 23, 2022 | [Strikes in eastern Syria](https://warpowers.lawandsecurity.org/reports/20220825a) |
| March 23, 2023 | [Strikes in eastern Syria](https://warpowers.lawandsecurity.org/reports/20230325a) |
| March 15, 2025 | [Yemen campaign](https://warpowers.lawandsecurity.org/reports/20250328a) |
| January 3, 2026 | [Strikes in Venezuela](https://warpowers.lawandsecurity.org/reports/20260105a) |

"No recent letter" doesn't mean no recent fighting. The campaign against ISIS was under way during the 2016 to 2018 events, and U.S. boat strikes [continued into the last days of December 2025](https://www.adn.com/nation-world/2025/12/31/us-military-strikes-three-more-alleged-drug-boats-killing-3-and-possibly-leaving-survivors/).

## Ordinary dates

For each event, in date order, draw two random dates on the same weekday within 26 weeks. Each must have:

- no such letter from 56 days before it to 27 days after
- eight measured weeks that don't overlap those of any event, or of any date already drawn

[draw_dates.py](../../tools/draw_dates.py) made the draw once. Its random seed is the ID of the change that recorded the approved rules in our private files, so nobody chose it.

| Event | Its two ordinary dates |
|---|---|
| March 19, 2011 | October 30, 2010 and July 23, 2011 |
| August 8, 2014 | March 14, 2014 and December 12, 2014 |
| October 12, 2016 | May 25, 2016 and December 21, 2016 |
| April 6, 2017 | June 15, 2017 and September 14, 2017 |
| April 13, 2018 | December 22, 2017 and September 7, 2018 |
| February 25, 2021 | October 22, 2020 and May 13, 2021 |
| August 23, 2022 | April 26, 2022 and June 28, 2022 |
| March 23, 2023 | November 10, 2022 and July 13, 2023 |
| March 15, 2025 | November 16, 2024 and May 24, 2025 |
| January 3, 2026 | November 1, 2025 and May 9, 2026 |

## Stories

1. Read Wikipedia's daily [Current events](https://en.wikipedia.org/wiki/Portal:Current_events) pages for days 56 to 29 before Day 0. Stopping before the measured weeks avoids picking a story at its peak.
2. Read each whole entry under "Law and crime" and "Politics and elections", or close variants of those headings. Keep U.S. stories. Leave out anything about the event or the country where it happened.
3. Take the three stories listed on the most days. Break ties by earliest listing, then alphabetically.
4. Give each story one short phrase that news readers would say and that points mainly to that story during its eight weeks.
5. Two reviewers do this separately and settle their differences before any search. Then the phrases are locked.

### How unclear cases are settled

- **A story** is one specific event, case, law, dispute, appointment or election, with its direct results. A person isn't a story. A person in two unrelated events is two stories.
- **One election is one story.** Everyone running for the same office counts together.
- **Days listed** means days with an entry mainly about the story. Several entries on one day count once. If an entry bundles several items, a story counts if it has its own bullet.
- **For a person,** use the surname. Use the full name if the surname is an everyday word, a place, or shared with someone else in the news.
- **For an election,** use the candidate its entries name on the most days. If several tie, use the one named first. Never use a sitting president's name.
- **If no phrase works,** skip the story, record it and take the next.
- **If the reviewers chose different phrases,** drop any that fails the test in step 4. Then prefer words in the article's title, then in the entry, then the shorter phrase.
- **No peeking.** Don't look up how much coverage a story got.

## Counting TV mentions

The source is the [Television News Explorer](https://tvnewsexplorer.gdeltproject.org/), which searches transcripts of CNN, Fox News and MSNBC (now MS NOW). [How the measure works](../../methods/tv-mentions.md).

- **Periods.** The 28 days before Day 0, and the 28 days starting on Day 0.
- **Rate.** Mentions per recorded hour.
- **Phrases.** Search each one exactly as listed. Put phrases of two or more words in quotation marks, because without them the tool ignores word order.
- **Two searches.** Run every search twice, at least an hour apart. If any number differs, run a third. Use the counts only if two complete runs match. Otherwise stop and report it.
- **Too few mentions.** Withhold a story on a channel if it has fewer than 100 mentions in the four weeks before.
- **Missing recordings.** Withhold a channel for a date if any day has less than half that channel's usual recorded time, meaning the median of the 56 days.
- **Search limit.** The tool stops counting at 5,000 mentions. If a search reaches that, split it into shorter periods. If a single day reaches it, withhold that story on that channel.

A story **fell** if its rate dropped by at least 25%, and **rose** if it went up by at least 25%.

Beside each result we also show whether the story was already falling before Day 0, and whether the result changes without the first day, the first week or the busiest day of each period. These don't change the headline.

## Checking the matches

For each story, check 24 excerpts: four from each period on each channel, or all of them if there are fewer.

- **Random choice.** Every counted mention has the same chance. The seed is `next-cases-excerpts-2026-12-31`.
- **What the checker sees.** The spoken words, about nine on average, and the text on screen from 15 seconds before to 15 seconds after. On-screen text usually includes the headline.
- **What the checker isn't told.** The period, date and channel. On-screen text may still give some of this away.
- **The verdict.** Right if the words and the screen together show it is about the story. Wrong if they show it is about something else. Unclear if they don't settle it. The headline doesn't decide alone, because a host can mention one story while the banner shows another.
- **No on-screen text.** Judge the spoken words alone, and report how often that happened.
- **If the verdict is unclear.** Look once at what else was said on that channel within 20 seconds before or after, then judge again by the same standard. Find those words by searching for common ones, such as "the" and "you", never for the story's phrase. If they don't settle it, or none come back, it stays unclear. A verdict of right or wrong is never reopened.
- **The limit.** If more than 10% are wrong or unclear, withhold that story on every channel.

On-screen text never counts as a mention. A story that no channel can measure isn't checked. AI does the checking. We publish how many were right, wrong and unclear, before and after looking at nearby words, but not the text itself. We also name any story that passed only because of the nearby words.

## The result

For each channel:

1. For each date, work out the share of its measurable stories that fell.
2. Compare each event with its own two ordinary dates, then average the differences. If one ordinary date can't be measured, use the other. Leave an event out if it has no measurable story, or if neither ordinary date does.
3. Test the difference by relabeling. In each group of three dates, pretend each one in turn was the event, and try every combination. The difference is **clear** if 5% or fewer of the combinations give one at least as large, in either direction. Otherwise we say "we can't tell".
4. Show the size of every change, in order.

**The headline** says "clear" only if at least two of the three channels are clear in the same direction. If the third is clear the other way, the headline says "we can't tell".

We publish rises, no change and withheld results too.

### Extra results

These appear beside the main result and **can't change the headline**.

- **Drop size.** Did event stories drop *further*, not just more often? Rank every story on a channel from biggest drop to biggest rise, average the ranks for each date, and use the same relabeling test.
- **Likely range.** Every difference that the main test can't rule out. Expect it to be wide, about 50 to 60 percentage points.
- **Leave one event out.** Repeat the test without each event, and name any event that changes the answer.

We chose the drop-size test using made-up data, against pass marks written first. An earlier version failed. This one narrowly missed one mark, gaining about 3.5 points where we had asked for 5. We kept it because it did better in every case and is only an extra.

## What this study can detect

We ran the calculator many times on made-up data in which 40% of ordinary stories fall. That 40% is a guess.

| Event stories that fall | Stories we can't measure | One channel is clear | The TV headline is clear |
|---|---|---|---|
| 80% | a fifth | 75% to 85% | 77% to 93% |
| 80% | a third | 68% to 73% | 69% to 82% |
| 65% | a fifth | 34% to 42% | 28% to 40% |
| 65% | a third | 29% to 34% | 17% to 31% |
| 40%, no real difference | either | about 4% | 0% to 2% |

The ranges cover how closely the channels, and stories from the same weeks, move together. A large effect would probably show. A medium one would probably be missed. A false headline would be rare.

## Articles, a follow-up

Articles ask whether online news shows the same pattern. The two results appear side by side and are never combined. **Articles can't change the TV headline.** If they disagree, we show both.

**Source.** [Media Cloud](https://www.mediacloud.org/), using the outlets in its "United States - National" collection labeled [print_native](https://www.mediacloud.org/documentation/source-guide), meaning they began in print. We saved [the list of 81](data/article_outlets.json) before looking at any totals. The label is optional, and 71 of the collection's 246 outlets have none, so some newspapers are left out.

**Which dates can be used.** For each date, keep only outlets with at least one article in each of the eight weeks. The date is usable if:

- at least 10 outlets remain
- no day has less than half the usual number of articles for that day of the week, meaning the median across the eight weeks
- the total for the four weeks after is within 25% of the total for the four weeks before

Articles are used only if at least 8 of the 10 events are usable, each with at least one usable ordinary date.

**Result of that check: articles failed.** Six events were usable: Libya 2011, Syria 2017, Syria 2021, Syria 2022, Syria 2023 and Yemen 2025. [Every daily total](data/article_coverage.json).

**The one change.** The rule was meant to catch missing records, but it also caught holidays, when papers publish less. So a low day is now excused if it is a [U.S. federal holiday](https://www.law.cornell.edu/uscode/text/5/6103) and has at least one article. Only the day itself counts, not the day after Thanksgiving, Christmas Eve or a weekday off in place of a weekend holiday. The holidays come [from the calendar](../../tools/federal_holidays.py), not from the totals.

**With that change, eight events are usable.** Iraq 2014 and Venezuela 2026 come back. Yemen 2016 and Syria 2018 still fail. [The new check](data/article_coverage_followup.json).

**What to keep in mind:**

- We made this change after seeing how many articles there were, and we knew it would bring articles back.
- We did not know what the articles would show. No story had been searched.
- Under the original rule, there would be no article result.

The article coverage rules are now closed. If another problem turns up, we will report it and leave them alone.

**Measure.** Use the same stories, phrases and dates. A story's rate is the share of all articles that contain its phrase, in the full text.

- Withhold a story with fewer than 100 matching articles in the four weeks before.
- It **fell** if its share dropped by at least 25%.
- Use the same relabeling test and 5% cutoff as TV. There is one article result, not one per outlet.
- Check 24 headlines per story, 12 from each period, or all of them if there are fewer. Withhold the story if more than 10% are clearly about something else.
- Collect the counts twice, as for TV. Collect both TV and articles before publishing either.

**What articles can't show:**

- A full report and a passing mention count the same, because Media Cloud doesn't supply the article's text.
- One wire story printed by many outlets may count many times.
- About [2% to 3% of stories from before 2023](https://www.mediacloud.org/documentation/errata) are credited to the wrong site, so our searches miss them.

## Known gaps

The recorded-hours files show that three event and channel pairs will be withheld:

| Event | Channel | Why |
|---|---|---|
| Libya, 2011 | MSNBC | 16 days with too little recorded |
| Libya, 2011 | CNN | March 25, 2011 |
| Venezuela, 2026 | CNN | December 24 and 25, 2025 |

Some ordinary dates near these events will lose results too.

Other limits:

- The list misses classified letters and actions with no letter. [NYU explains what its database leaves out](https://warpowers.lawandsecurity.org/methodology).
- Several strikes were announced in the evening, so most of Day 0's coverage came before the news.
- The four weeks after October 12, 2016 end on Election Day.
- Three stories from the same weeks aren't independent. That is why the test compares dates, not 90 separate stories.

## Changes so far

**All of these came before any count of the 90 stories.**

| Date | Change | What we knew at the time |
|---|---|---|
| December 30, 2026 | Rules approved, then dates drawn and a first list of stories picked | Recorded hours, and the first study's counts |
| December 31 | **Story rules changed and all 90 stories picked again.** The dates stayed the same | The first list of stories |
| December 31 | Calculator built, and extra results added | Article totals for some dates |
| December 31 | **Holiday fix for articles** | How many articles there were each day, and that the change would bring articles back |
| December 31 | On-screen text added to the check of TV excerpts | How it worked on 12 excerpts from the first study |
| December 31, after these rules were published | **Nearby words added for unclear TV excerpts** | How it worked on 12 practice excerpts, none about the 90 stories |

**Why the story rules changed.** The first rules allowed only names from an article's title, never places or everyday words. That left out major stories such as the Parkland school shooting and the 2025 government shutdown. They also let three rivals in one election fill all three places for one date. The [first list](data/stories_first_list.json) is here so you can compare.

The new rules leave more to judgment. That is why we locked the phrases, list the risky ones and check a sample of mentions.

**Why nearby words were added.** An excerpt is only about nine words long, and an unclear one counts against its story. So a story could be withheld because the excerpts were too short, not because the phrase was wrong.

We tried this on 12 practice excerpts, six of them unclear. The nearby words settled two of the six. The search tool returns only scraps of what was said, and for one of the 12 it returned nothing.

This change can only help a story pass, never make one fail that would have passed. That is why we will name any story it saves. The 10% limit stays the same.

The practice excerpts came from 252 mentions of six words: "Dallas", "Harvey", "Jackson", "Orlando", "Paris" and "Sandy". To draw them, we counted those words over four weeks each. None is a phrase in this study.

We will add any later change here, with its date and what we knew when we made it.
