# Dog the Wag Research

**When a big event happens, does the news stop talking about other stories?**

People often say a war or crisis was used to "wag the dog", meaning to distract from something else. We measure what can be measured: whether coverage of a story changed, by how much, and how sure we can be. Coverage counts alone can't show that anyone *meant* to distract the public.

This repository holds the data, rules and calculations behind our work, so anyone can check it.

## Studies

| Study | Question | Status |
|---|---|---|
| [Epstein and Operation Epic Fury](studies/epstein-epic-fury/) | Did CNN, Fox News and MSNBC mention Epstein less often after the operation began? | Exploratory. No independent review yet |

## Start here

- **Just want the answer?** Open a study's page above. Each one starts with a plain-English result.
- **Want the numbers?** Each study has a `daily.csv` file that opens in any spreadsheet.
- **Want to check our work?** [Rebuild the result](#rebuild-a-result) or read [how we measure TV mentions](methods/tv-mentions.md).
- **Think we're wrong?** Good. Read [how to challenge a study](CONTRIBUTING.md) and open an issue.

## How this is organized

| Folder | What it holds |
|---|---|
| [`studies/`](studies/) | One folder per study: result, limitations, rules, data, and how to challenge it |
| [`methods/`](methods/) | How we measure things, shared across studies |
| [`tools/`](tools/) | The programs that turn the data into results |
| [`tests/`](tests/) | Checks that the published results match the data |

## Rebuild a result

You need Python 3.10 or later and nothing else. From the top folder:

```bash
python3 tools/tv_comparison.py --release --study studies/epstein-epic-fury/data/study.json --output-dir build
```

Open `build/tv-comparison.html` in a browser. To run every check:

```bash
python3 -m unittest discover -s tests
```

## What we want to add

These are goals, not promises:

- **Comparison cases.** Other events and ordinary dates, measured the same way, to learn whether a drop is unusual. We aim to publish those rules here before we search.
- **News articles,** alongside TV.
- **A free public dashboard** for exploring every study.

## How AI is used

An AI system, Claude, helped design the first study, wrote the programs, collected the counts, checked samples and drafted these documents. A person approved the rules and made the decisions. No independent person has reviewed the work yet, which is one reason it is public.

## Credits and reuse

TV counts come from the [Television News Explorer](https://tvnewsexplorer.gdeltproject.org/), run by the [GDELT Project](https://www.gdeltproject.org/) using the [Internet Archive's TV News Archive](https://archive.org/details/tv). If you use the counts, credit and link to both.

We haven't chosen a license for our own code and writing yet. Until we do, you're welcome to read, run and criticize it. Please open an issue before reusing it elsewhere.
