# The 90 stories

**Status: locked on December 31, 2026, before any TV or article search for them.** We picked them with [these rules](RULES.md#stories). [stories.json](data/stories.json) has the same list for programs.

## Problems we know about

- **30 of the 90 stories were listed on only one day.** Some may have too few mentions to measure.
- **Some phrases are broad.** "Trump" for the 2024 election also picks up his transition and court cases. "Portland", "inauguration", "Letitia James" and "serial shooter" have similar problems. The check of excerpts should catch the worst ones, and those stories would be withheld.
- **Some phrases are narrow.** "Abortion in Oklahoma" misses "Oklahoma abortion ban". A narrow phrase gives fewer mentions, not wrong ones.
- **The election rule gives an odd result once.** For October 12, 2016 it picks Gary Johnson, a minor candidate, because Wikipedia's entries named him on the most days.
- **Big stories can miss out.** The Uvalde school shooting was listed on one day, because it happened near the end of the 28 days we read.
- **Ties decide some places.** When every story has one day, the earliest one wins, whatever its size.
- **Three phrases repeat:** Mueller four times, and Trump and Ossoff twice each.

## How they were picked

Two AI reviewers each read every entry for all 30 dates, without seeing each other's picks. They chose the same story for 81 of the 90 places, and the same phrase for 71 of those. A third AI step settled the rest, and it had already seen our first list. A program then worked out every day count and rank.

One question wasn't covered by the rules: how to count an entry that bundles several stories. We settled it one way for every date, after seeing both reviewers' picks. **That replaced two stories both reviewers had chosen:** the Todd Kohlhepp murders for December 21, 2016, and the bomb threats against Jewish community centers for April 6, 2017.

The project's owner approved the list. No person rechecked each pick against Wikipedia.

## All 90 stories

Each event is followed by its two ordinary dates. "Days" is how many of the 28 days Wikipedia listed the story.

| Date | Kind | Search phrase | Story | Days | What the phrase may also pick up, or miss |
|---|---|---|---|---:|---|
| March 19, 2011 | **Libya** | Bradley Manning | Bradley Manning's detention over the leak to WikiLeaks | 3 | None flagged |
| March 19, 2011 | **Libya** | health care law | Legal and political fight over the 2010 health care law | 3 | Occasionally state health laws |
| March 19, 2011 | **Libya** | Patriot Act | Extension of the Patriot Act | 2 | None flagged |
| October 30, 2010 | ordinary | Terry Jones | Florida pastor's plan to burn Qurans on September 11 and the reaction | 3 | The Monty Python actor and others named Terry Jones |
| October 30, 2010 | ordinary | don't ask, don't tell | Court rulings against the military's don't ask, don't tell law | 2 | None flagged |
| October 30, 2010 | ordinary | Teresa Lewis | Execution of Teresa Lewis in Virginia | 2 | Little; executed before the measured weeks |
| July 23, 2011 | ordinary | Romney | 2012 Republican presidential primary | 2 | None flagged |
| July 23, 2011 | ordinary | Weiner | Anthony Weiner's lewd photos and resignation | 2 | None flagged |
| July 23, 2011 | ordinary | Dugard | Sentencing of the Garridos for kidnapping Jaycee Dugard | 1 | Her July 2011 memoir and interviews, which are about the same case |
| August 8, 2014 | **Iraq** | Guccifer | U.S. indictment of the hacker Guccifer | 1 | None flagged |
| August 8, 2014 | **Iraq** | Redskins name | Cancellation of the Washington Redskins trademarks | 1 | The wider dispute over the team's name. 'Redskins' alone would pick up football |
| August 8, 2014 | **Iraq** | Alice Corp | Supreme Court ruling limiting software patents | 1 | May be said rarely |
| March 14, 2014 | ordinary | Bridgegate | Bridgegate: the Fort Lee lane closures and Chris Christie | 2 | None flagged |
| March 14, 2014 | ordinary | Dennis McGuire | Prolonged execution of Dennis McGuire in Ohio | 1 | Other people of that name |
| March 14, 2014 | ordinary | McDonnell | Corruption indictment of Bob McDonnell and his wife | 1 | McDonnell Douglas aircraft |
| December 12, 2014 | ordinary | Marysville | Marysville Pilchuck High School shooting | 2 | Towns called Marysville in other states |
| December 12, 2014 | ordinary | Bracamontes | Killing of two sheriff's deputies in the Sacramento area | 1 | May miss early reports that gave his name as Marquez |
| December 12, 2014 | ordinary | Frein | Capture of Eric Frein | 1 | None flagged |
| October 12, 2016 | **Yemen** | Gary Johnson | 2016 presidential election | 4 | Other people named Gary Johnson |
| October 12, 2016 | **Yemen** | Chris Brown | Chris Brown's arrest for assault | 2 | His music, celebrity news and other people named Chris Brown |
| October 12, 2016 | **Yemen** | Darren Sharper | Sentencing of Darren Sharper for rape | 1 | None flagged |
| May 25, 2016 | ordinary | Trump | 2016 presidential election | 13 | His business and other news |
| May 25, 2016 | ordinary | bathroom bill | North Carolina's House Bill 2 | 3 | Similar bills in other states and the federal school guidance |
| May 25, 2016 | ordinary | Flint | Flint water crisis | 2 | None flagged |
| December 21, 2016 | ordinary | transition team | Trump's presidential transition | 6 | Other transitions, such as governors' |
| December 21, 2016 | ordinary | anti-Trump protests | Protests against Trump's election | 5 | Protests over his inauguration |
| December 21, 2016 | ordinary | email server | Clinton email investigation | 3 | Hacked Democratic Party servers and emails |
| April 6, 2017 | **Syria** | travel ban | Trump's travel ban and the court challenges to it | 4 | The March ban on laptops on some flights; travel bans by other countries |
| April 6, 2017 | **Syria** | Flynn | Michael Flynn's resignation as national security adviser, and his replacement | 2 | Other people named Flynn |
| April 6, 2017 | **Syria** | Alexander Acosta | Trump's choice for labor secretary: Puzder withdraws, Acosta is named | 2 | His later work as labor secretary. Full name because of the CNN reporter Jim Acosta |
| June 15, 2017 | ordinary | Ossoff | Georgia 6th district special election (Ossoff v. Handel) | 4 | None flagged |
| June 15, 2017 | ordinary | Arkansas executions | Arkansas's run of executions before its lethal drug expired | 3 | may miss wording such as 'executions in Arkansas'; few mentions likely by the measured weeks |
| June 15, 2017 | ordinary | Mueller | Investigations of Russian interference in the 2016 election | 3 | None flagged |
| September 14, 2017 | ordinary | Obamacare | Senate effort to repeal Obamacare | 3 | ordinary coverage of insurance markets and enrollment |
| September 14, 2017 | ordinary | Scaramucci | Scaramucci's appointment and firing as communications director | 2 | his later TV appearances |
| September 14, 2017 | ordinary | transgender ban | Ban on transgender people serving in the military | 2 | may miss 'ban on transgender troops'; could pick up bathroom bills |
| April 13, 2018 | **Syria** | Mueller | Investigations of Russian interference in the 2016 election | 6 | None flagged |
| April 13, 2018 | **Syria** | Parkland | Parkland school shooting and its aftermath | 6 | None flagged |
| April 13, 2018 | **Syria** | bump stocks | Federal ban on bump stocks | 2 | may pick up state bans and the Parkland gun debate |
| December 22, 2017 | ordinary | Mueller | Investigations of Russian interference in the 2016 election | 3 | None flagged |
| December 22, 2017 | ordinary | Northam | Virginia governor's election | 2 | his work as governor-elect |
| December 22, 2017 | ordinary | Sutherland Springs | Sutherland Springs church shooting | 2 | None flagged |
| September 7, 2018 | ordinary | Mueller | Investigations of Russian interference in the 2016 election, with Manafort's trial | 2 | None flagged |
| September 7, 2018 | ordinary | April Tinsley | Arrest in the 1988 murder of April Tinsley | 1 | few mentions likely |
| September 7, 2018 | ordinary | Butina | Maria Butina charged as a Russian agent | 1 | None flagged |
| February 25, 2021 | **Syria** | Capitol riot | January 6 Capitol attack and its aftermath | 16 | overlaps the impeachment trial |
| February 25, 2021 | **Syria** | Ossoff | Georgia Senate election, Ossoff v. Perdue | 6 | his work as a senator |
| February 25, 2021 | **Syria** | inauguration | Biden's transition and inauguration | 6 | past inaugurations, and use as a time marker |
| October 22, 2020 | ordinary | Portland | Portland protests, with the Danielson and Reinoehl killings | 5 | large city: local news, sports, weather and Portland, Maine |
| October 22, 2020 | ordinary | Daniel Prude | Killing of Daniel Prude and the Rochester protests | 3 | None flagged |
| October 22, 2020 | ordinary | hysterectomies | Allegations of hysterectomies at a Georgia immigration jail | 2 | general medical coverage |
| May 13, 2021 | ordinary | Daunte Wright | Police killing of Daunte Wright and protests | 3 | None flagged |
| May 13, 2021 | ordinary | Boulder | Boulder supermarket shooting | 2 | the city in other news, and the everyday word for a rock |
| May 13, 2021 | ordinary | Whitmer kidnapping | Plot to kidnap Governor Whitmer | 2 | May miss wordings such as 'plot to kidnap Governor Whitmer' |
| August 23, 2022 | **Syria** | Allen, Kentucky | Shooting of police officers in Allen, Floyd County, Kentucky | 2 | May pick up coverage of the late-July 2022 eastern Kentucky floods, which also hit Floyd County |
| August 23, 2022 | **Syria** | Highland Park | Highland Park Independence Day parade shooting | 2 | Other places called Highland Park (Texas, Michigan, Los Angeles) |
| August 23, 2022 | **Syria** | Guidestones | Bombing of the Georgia Guidestones | 1 | None flagged |
| April 26, 2022 | ordinary | January 6 | January 6 Capitol attack prosecutions | 2 | may miss 'January 6th'; 'Capitol riot' is the alternative |
| April 26, 2022 | ordinary | serial shooter | Shootings of homeless men in New York and Washington | 2 | Other serial shooters |
| April 26, 2022 | ordinary | Cain Velasquez | Cain Velasquez charged with attempted murder | 1 | sports coverage |
| June 28, 2022 | ordinary | abortion in Oklahoma | Oklahoma's abortion bans | 2 | may miss 'Oklahoma abortion ban'; few mentions likely |
| June 28, 2022 | ordinary | Roe | Leak and ruling in the case overturning Roe v. Wade | 2 | a surname and an everyday word |
| June 28, 2022 | ordinary | Indian boarding schools | Report on deaths at Native American boarding schools | 1 | may miss 'Native American boarding schools'; Canada's schools |
| March 23, 2023 | **Syria** | Tyre Nichols | Killing of Tyre Nichols by Memphis police | 1 | None flagged |
| March 23, 2023 | **Syria** | Majid Khan | Release of Majid Khan from Guantanamo Bay | 1 | Other people of the same name; likely very little coverage |
| March 23, 2023 | **Syria** | Michigan State shooting | Michigan State University shooting | 1 | None flagged |
| November 10, 2022 | ordinary | Nury Martinez | Los Angeles City Council leaked-recording scandal | 2 | None flagged |
| November 10, 2022 | ordinary | Letitia James | New York attorney general's civil fraud lawsuit against Donald Trump and his company | 1 | Her November 2022 re-election and other cases from her office |
| November 10, 2022 | ordinary | Mosquito Fire | Mosquito Fire and the criminal investigation of PG&E's role | 1 | Mostly the fire itself rather than the investigation |
| July 13, 2023 | ordinary | DeSantis | 2024 Republican presidential primary | 4 | His work as Florida governor, including the Disney dispute |
| July 13, 2023 | ordinary | Saipov | Sentencing of Sayfullo Saipov for the 2017 New York truck attack | 1 | None flagged |
| July 13, 2023 | ordinary | U-Haul crash | U-Haul crash at Lafayette Square near the White House | 1 | Other crashes involving U-Haul trucks |
| March 15, 2025 | **Yemen** | federal funding freeze | Federal grant and funding pause | 3 | Later freezes aimed at universities, foreign aid or single agencies |
| March 15, 2025 | **Yemen** | TikTok ban | TikTok ban | 2 | TikTok bans in other countries or on government devices |
| March 15, 2025 | **Yemen** | Capitol rioters | Pardons of January 6 defendants | 2 | Other mentions of the January 6 attack |
| November 16, 2024 | ordinary | Trump | 2024 presidential election | 3 | High: after the vote it also picks up his transition, appointments and court cases |
| November 16, 2024 | ordinary | Birmingham shooting | Birmingham, Alabama mass shooting | 1 | Other shootings in Birmingham, Alabama, or Birmingham, England |
| November 16, 2024 | ordinary | Boulder shooting | Conviction and sentencing of the 2021 Boulder supermarket gunman | 1 | Any other shooting in Boulder |
| May 24, 2025 | ordinary | Abrego Garcia | Deportation of Kilmar Abrego Garcia | 2 | None flagged |
| May 24, 2025 | ordinary | Tesla Takedown | Protests at Tesla dealerships against Elon Musk | 1 | None flagged |
| May 24, 2025 | ordinary | marathon speech | Cory Booker's record Senate speech | 1 | Other long speeches |
| January 3, 2026 | **Venezuela** | longest government shutdown | 2025 federal government shutdown | 2 | Mentions of the 2018-2019 shutdown |
| January 3, 2026 | **Venezuela** | Texas redistricting | Texas redistricting | 2 | None flagged |
| January 3, 2026 | **Venezuela** | Epstein files | Release of the Epstein files | 2 | None flagged |
| November 1, 2025 | ordinary | Charlie Kirk | Killing of Charlie Kirk | 2 | Tributes and his organization's activities |
| November 1, 2025 | ordinary | Midway Blitz | Operation Midway Blitz immigration crackdown in Illinois | 1 | None flagged |
| November 1, 2025 | ordinary | Jean Carroll | E. Jean Carroll's defamation case against Trump | 1 | None flagged |
| May 9, 2026 | ordinary | Joe Kent | Joe Kent's resignation as counterterrorism chief | 1 | His later comments on the Iran war |
| May 9, 2026 | ordinary | Cosby | Civil verdict against Bill Cosby | 1 | Mentions of his television work |
| May 9, 2026 | ordinary | social media addiction trial | Jury verdict against Meta and Google over social media addiction | 1 | Other social media addiction trials against the same companies |
