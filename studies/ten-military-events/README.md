# Do other news stories fade faster when a military strike begins?

**Status: plan only. There are no results yet.** This page and the [rules](RULES.md) were published before we counted a single mention of any story in the study. We have changed the rules once since then, also before counting: [how we check unclear excerpts](RULES.md#changes-so-far).

## The question

Our [first study](../epstein-epic-fury/) found that TV mentions of Epstein fell sharply after the U.S. operation against Iran began. But news stories fade all the time. Is a drop like that unusual, or is it what normally happens?

One story can't answer that. So this study compares **90 stories around 30 dates**.

## The plan

1. **Ten military events, picked by a rule.** We use the letters presidents send Congress after ordering strikes. We take the first letter each year that had no other such letter in the eight weeks before it.
2. **Twenty ordinary dates, drawn at random.** Each event gets two. They fall on the same day of the week, within six months of the event, with no such letter around that time.
3. **Three news stories for each date.** They are the U.S. legal and political stories that Wikipedia's daily news pages listed on the most days, four to eight weeks before the date.
4. **Count.** How often did CNN, Fox News and MSNBC say a short phrase for each story, such as "Parkland", in the four weeks before and the four weeks after?
5. **Compare.** Did stories drop more often after military events than after ordinary dates?

[See the ten events](RULES.md#events) · [See all 90 stories](STORIES.md)

## What the answer could look like

- **"Yes, clearly":** stories dropped more often after military events, by more than luck would usually explain, on at least two of the three channels.
- **"No, the opposite":** stories dropped less often after military events, by the same test.
- **"We can't tell":** anything else.

We will publish the answer whichever it is.

**"We can't tell" won't mean nothing happened.** Tests on made-up data suggest the study would usually catch a large effect and would often miss a medium one. [See the numbers](RULES.md#what-this-study-can-detect).

**None of these answers would show that anyone meant to distract the public.**

## News articles are a follow-up

We will also check online news from U.S. outlets that began in print, using a free archive called [Media Cloud](https://www.mediacloud.org/). We tested how complete its records are before searching for any story.

**Our first rule threw articles out.** Only six of the ten events had complete enough records, and we needed eight. But the rule had a mistake. It treated Thanksgiving, Christmas and New Year's Day as missing records, when papers simply publish less on holidays.

**We fixed that one mistake, and exactly eight events now pass.** We made the change after seeing the records, and we knew it would bring articles back. We had not seen a count for any story. Because the fix came late, TV stays the main result, and articles can't change it. [Full details](RULES.md#articles-a-follow-up).

## Limitations

The most serious:

1. **Many of these strikes were small.** They may not push other news aside the way a war does.
2. **Ten events is not many.** Only large differences are likely to show.
3. **The events are not all of them.** The 2020 killing of Iran's General Qassem Soleimani is missing, because the letter about it was classified.
4. **"Ordinary" doesn't mean quiet.** Other news, and sometimes other military action, was going on.
5. **A phrase is not a story.** "Portland" picks up more than the 2020 protests. We list [the known risk for each phrase](STORIES.md#all-90-stories) and check a sample of mentions.

Other limits:

- **Some results are already lost.** Too little TV was recorded on some days to use CNN or MSNBC for Libya in 2011, or CNN for Venezuela in 2026.
- **Some stories may be mentioned too rarely to measure.** Wikipedia listed 30 of the 90 on only one day.
- **Mentions aren't coverage.** A passing mention counts the same as a full report.
- **The channels aren't independent.** They often cover the same news.
- **Wikipedia's editors follow the news,** so the choice of stories isn't neutral.
- **AI did most of the work.** It helped design the study, picked the stories by the rules, wrote the programs and drafted this page. The project's owner approved the rules and the stories. No independent person has reviewed it.

## How to challenge this plan

Now is the best time, before there are results.

- **Is the comparison fair?** Would you pick the events or ordinary dates another way?
- **Check the draw.** Run `python3 tools/draw_dates.py` and compare it with [ordinary_dates.json](data/ordinary_dates.json).
- **Check the stories.** Open Wikipedia's [Current events](https://en.wikipedia.org/wiki/Portal:Current_events) pages for one date and follow [the rules](RULES.md#stories). Do you get the same three?
- **Question a phrase.** Does it point to the right story? What would it miss?
- **Test the calculator** with made-up numbers: `python3 tools/study_simulation.py`

[Open an issue](https://github.com/untwist/dog-the-wag-research/issues/new/choose) to tell us what you find. If you spot a mistake before we count, we will say so here and explain any change.

## Files

| File | What it holds |
|---|---|
| [RULES.md](RULES.md) | The full rules, and every change made so far |
| [STORIES.md](STORIES.md) | All 90 stories, their search phrases and known risks |
| [data/stories.json](data/stories.json), [data/ordinary_dates.json](data/ordinary_dates.json) | The same stories and dates, for programs |
| [data/stories_first_list.json](data/stories_first_list.json) | The first list of stories, which we replaced |
| [data/article_coverage.json](data/article_coverage.json) | The article check under the original rule, with every daily total |
| [data/article_coverage_followup.json](data/article_coverage_followup.json) | The same check with federal holidays excused |
| [data/article_outlets.json](data/article_outlets.json) | The 81 news outlets in the article check |

The programs that will calculate the result are in [tools](../../tools/): `study_calculator.py`, `study_extras.py` and `study_simulation.py`.
