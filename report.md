# Who Sets Boulder's Agenda? Town-Gown Issues in the City Council, CU Boulder Today, and the Boulder Reporting Lab

INFO 4617 Web Data Science, Final Project

## Introduction

A city and its university share the same streets, but they do not always share the same story. Boulder is a college town, and much of what happens at City Council ends up touching CU Boulder in some way, whether the issue is student housing, the parties on the Hill or the land CU owns south of town. These are usually called town-gown issues, and the city, the university and the local news all have something to say about them.

This project began with a simple question.

**Who brings a town-gown issue up first in Boulder, the City Council, CU Boulder or the local news?**

More precisely, when monthly attention to an issue rises in one source, I wanted to know whether it rises before, after or at the same time as the others. A second question followed close behind, which was whether the news, when it covers these issues, ends up sounding more like the city or more like the university.

Both are agenda-setting questions, which ask less about what people think and more about which issues they end up thinking about in the first place. Most of that research looks at national news, so I wanted to test it locally in a city small enough that I could collect nearly everything each source published. I cannot measure intent, because no document explains why someone chose to raise an issue when they did, but I can measure timing and I can measure whose words the news ends up using.

I wrote five hypotheses before collecting any data. My first was that the council brings up housing rules and CU South before anyone else, and my second was that CU brings up its own growth and housing before anyone else. My third was that the news brings up sudden events first, such as trouble on the Hill, and my fourth was that the news uses the city's language more than CU's. My fifth was that housing makes up most of what all three sources talk about. My thinking was that the council moves on a schedule, CU plans its own growth, and the news reacts to events while its reporters spend most of their time covering city hall.

The answer matters to more than one group. A newsroom like the Boulder Reporting Lab would want to know whether its coverage drives city business or simply follows it, and council members and city staff would want to know how issues find their way onto the agenda. CU's government relations office and student government would want to know how much the university shapes the city decisions that affect students every day.

As a CU Boulder student, I stand on the "gown" side of this story. That closeness helped me know which issues to look for, but it also meant I had to be careful not to expect results that confirmed what I already believed about who holds power in this city.

## Background: CU South

In Boulder over the last decade, the largest town-gown debate has been CU South. CU owns a large piece of land in south Boulder near South Boulder Creek. Following the 2013 flood, the city wanted part of that land for flood protection, and CU wanted to build housing on it, but neither could happen until the land was annexed into the city.

There were four main decisions. On July 11, 2017, the council approved the Boulder Valley Comprehensive Plan update and the CU South Guiding Principles, which opened annexation talks. On September 21, 2021, the council approved the annexation agreement by a 6-1 vote. Voters then decided Ballot Measure 302 in November 2021, and the annexation went ahead. A year later, on November 8, 2022, Ballot Measure 2F tried to repeal the annexation and failed 54% to 46%.

These dates give me fixed points to measure against, since a source talking about CU South well before a decision was helping set the agenda while a source that only started afterward was following.

## Data

I used one source for the city, one for the news and one for the university.

| Source | URL | Format | Method (chapter) |
|---|---|---|---|
| Boulder City Council signed minutes | documents.bouldercolorado.gov/WebLink | PDF | Folder listing request (Ch. 9), converted with Datalab (Ch. 13) |
| Boulder Reporting Lab | boulderreportinglab.org | JSON | WordPress API (Ch. 4–5) |
| CU Boulder Today | colorado.edu/today | HTML | Sitemap and static scraping (Ch. 6) |

For the city, I used the Boulder City Council signed minutes. The city keeps its records in a Laserfiche archive, where the Signed Minutes folder (ID 10888) holds a folder for every year. Its pages load through a hidden request called `GetFolderListing2`, which I first found in the browser's Network tab during lab 9, so I used it again here to collect each document ID. I downloaded 188 meetings as PDFs, and they split into 1,547 agenda items.

For the news, I used the Boulder Reporting Lab, a nonprofit local newsroom that started in October 2021. The site runs on WordPress, so its API returns each article's date, title, link and text. I collected 1,921 articles from October 30, 2021 to November 2026.

For the university, I used CU Boulder Today, the university's official news site. Its RSS feed only reaches back a few weeks, but its sitemap lists every article, and each article's link carries its date. Most CU articles are about research, so I only downloaded the ones with a town-gown word in the link, which gave me 3,135 articles from January 2016 to November 2026.

The three sources do not cover the same years. The Reporting Lab only begins in late October 2021, so before that I can only compare the council and CU. The council minutes stop on July 23, 2025, when meetings moved to a platform called OneMeeting whose robots.txt does not allow automated access. The council minutes also have only 5 meetings from 2016 and none from 2017 or 2018. The archive has those years, but they did not make it through my download and conversion, so in practice the council data runs from mid-2019 to mid-2025. All three sources only overlap from November 2021 to July 2025, which is about 45 months.

## Methods

Every request I made carried a User-Agent with my email, checked robots.txt first (Ch. 2) and stopped on any response other than a 200. I waited 2 seconds between requests, and 30 seconds for the city's archive, because in lab 9 it stopped answering after about 15 fast requests. Everything was cached to disk (Ch. 7), so nothing downloads twice. The first full run took about 3.5 hours, nearly all of it waiting on the city.

My proposal planned to pull text from the PDFs with pdfplumber, but I switched to the document tools from week 13 instead. I sent each PDF to Datalab's convert API, which returns the text as Markdown. All 188 conversions came to 1,047 pages and cost about $4.17, which stayed inside Datalab's $10 free credit. A council meeting covers many issues at once, so I split each set of minutes into agenda items. Before splitting, I removed the public comment sections, since members of the public are named there. Each agenda item and each article counts as one item.

My proposal also planned to collect everything on every civic topic, which would have been far too much for one semester. I narrowed the project to town-gown issues and filtered in two passes. The first pass used keywords like CU, students, campus and occupancy, and it was meant to catch too much. It cut the council items from 1,547 to 191 and the Reporting Lab articles from 1,921 to 797. The second pass used embeddings. I turned every remaining item into a vector, did the same for a short description of what I mean by town-gown issues, and ranked the items by how similar they were to that description. I kept the top quarter, which meant a similarity of 0.362 or higher. That left 62 council items, 236 Reporting Lab articles and 609 CU articles.

The free embedding model from lab 13 was retired on November 23, 2026, and its replacement kept hitting the daily limit, so I switched to Voyage AI's paid `voyage-4-lite` through OpenRouter. The whole project cost about 5 cents.

Before looking at any data, I wrote six themes with a one-sentence description for each. Three were about housing and growth, and the others covered the Hill, transportation and formal agreements between the city and CU. Every item went to the theme it was closest to. I also used k-means to see what groups the documents would form on their own.

To find who goes first, I looked at each source month by month and calculated the share of its items about each theme. Then I compared each pair of sources by shifting one line up to 3 months in either direction and finding where the two matched best. A best match with the council's line moved a month later means the council is about a month ahead. I also read through the busiest months by hand.

For framing, I averaged the council's vectors on a theme to stand for the city's language, and CU's vectors to stand for the university's. Each Reporting Lab article on that theme then got a score equal to its similarity to the city minus its similarity to CU. A score above zero leans toward the city, and a score below zero leans toward CU. I used a bootstrap to get 95% confidence intervals. Only CU South had enough items from all three sources, so the framing result covers CU South alone.

## Findings

Two of my five hypotheses held.

### Finding 1: Each source focuses on something different

![Share of each source's town-gown items in each theme](chart_themes.png)

Almost all of the council's town-gown items landed in CU South, at 97%, while CU Boulder Today was mostly about campus growth, at 63%. The Reporting Lab sat in between, with about half of its articles on CU South and about a third on campus growth.

Housing rentals, campus growth and CU South together make up 98% of council items, 87% of Reporting Lab articles and 80% of CU articles. That means H5 held on paper, but the items themselves show a messier picture. Some Reporting Lab articles about homelessness and city budget votes were sorted into CU South, and some CU articles about orientation and homecoming were sorted into campus growth. The housing and rentals theme received only 2 items in total. The k-means groups agree, with one group built around words like "unhoused" and "ranked-choice" still matching CU South. Housing and CU South really are the center of town-gown coverage, but the exact percentages overstate how much.

### Finding 2: The council usually comes before the news

Across all town-gown items, the council was about two months ahead of the news, and CU was about three months ahead of the news. The council was also about three months ahead of CU. These correlations are weak to moderate, between 0.14 and 0.36, and the council and the news only overlap for 45 months. I read them as patterns rather than proof.

On CU South, the council and CU moved together, and both moved ahead of the news. Even so, H1 did not hold, because the council led in only 1 of 2 comparisons. It was ahead of the news, but it moved at the same time as CU instead of before it.

In my proposal, I said it would surprise me if the news always followed the council. That turned out to be the clearest finding. Local news, at least on these issues, mostly follows the city's schedule.

### Finding 3: CU follows on its own growth

I expected CU to lead on its own growth, and it did not. On campus growth, both the council and the news were ahead of CU, which led in 0 of 2 comparisons, so H2 did not hold.

I think this says something about what CU Boulder Today is. It is a communications site, and it tends to announce decisions once they are made rather than while they are still being debated. The university may shape its growth long before anyone reads about it, but that work does not happen in public or in the documents I collected.

### Finding 4: The news leads when something sudden happens

On the Hill, the news was about two months ahead of the council, so H3 held. The news reacts to disturbances first, and the council answers later through enforcement and new rules.

CU was ahead of the news on the Hill, which makes sense, because the university sends safety messages to students right away. With sudden events, whoever is closest to the students may be the first to say something.

### Finding 5: The CU South decisions

![Share of each source's items about CU South, with the four decisions marked](chart_cu_south.png)

The CU South chart shows the timing most clearly. CU Boulder Today's attention to CU South rose in the first half of 2017, before the council approved the plan update that July. It had 15 town-gown items in the three months before that vote. The council has no data for 2017, so I cannot compare the two there.

Before the 2021 annexation vote, the council had 7 town-gown items in the three months leading up to it and only 1 in the three months after. CU had 17 before and 17 after, and the Reporting Lab had not started yet.

The Reporting Lab's first town-gown article came on October 31, 2021, two days before the vote on Measure 302 and right after the newsroom launched. It had 1 item before that vote and 7 after. By Measure 2F in November 2022 the Reporting Lab was established, with 10 items before that vote and 11 after, and its CU South coverage peaked at about 22% of its articles right around the vote. The council and CU had been talking about this issue for years, and the news mostly showed up once it turned into an election issue.

February 2024 was one of the three busiest months, and the only one of them that includes all three sources. It follows the same pattern. On February 1, the council took up a resolution and an ordinance annexing CU South land. Over the next three weeks, the Reporting Lab ran several CU South stories, including one on a crucial decision looming for the flood project and another on a joint meeting about it. The council moved first, and the news followed within the month.

### Finding 6: The news does not clearly take a side

![Framing score for CU South, with 95% confidence interval](chart_framing.png)

On CU South, the average framing score for Reporting Lab articles was +0.004, with a 95% confidence interval from -0.004 to +0.012. That range includes zero, so H4 did not hold. The news does not clearly sound more like the city or more like CU.

Part of the reason is that the city and CU already use almost the same language. The council's and CU's language on CU South had a similarity of 0.77, since both use words like annexation, flood mitigation and open space.

This does not make the Reporting Lab perfectly neutral, since embeddings measure what a text is about rather than which side it takes.

### Summary of hypotheses

| | Hypothesis | Held? | Evidence |
|---|---|---|---|
| H1 | The council leads on housing and CU South | No | The council led in 1 of 2 comparisons |
| H2 | CU leads on its own growth | No | CU led in 0 of 2 comparisons |
| H3 | The news leads on sudden events | Yes | On the Hill, the news was about 2 months ahead of the council |
| H4 | The news uses the city's language | No | Framing +0.004 (95% CI -0.004 to +0.012) |
| H5 | Housing dominates all three sources | Yes | 98% of council, 87% of Reporting Lab and 80% of CU items |

## Limitations

Timing is not cause. The council talking about something two months before the news does not prove it caused the coverage, since both could be reacting to something else, like a CU announcement or a lawsuit.

In my proposal, I named the council PDFs as the biggest risk, and that is where the project took its biggest hit. The 2017 and 2018 minutes never made it through, so the sources overlap for less than four years and the 2017 plan decision has no council data at all. The overall correlations were only between 0.14 and 0.36, and with 45 overlapping months, small changes in the data could change who looks like the leader.

The themes are noisy. Homelessness and election stories ended up in CU South, campus-life stories ended up in campus growth, and the housing and rentals theme received only 2 items. This affects H5 the most.

The filter keeps the top quarter by similarity, which is a fixed rule rather than a perfect line between town-gown issues and everything else. Some real town-gown items were likely dropped, and some unrelated ones were kept.

## Ethics

The council minutes are public records. The articles are copyrighted, so their text stayed only in my local cache to make embeddings, and the repository only holds things like dates, titles and scores. I removed public comment sections before the analysis and did not store bylines or the names of people quoted in articles. OneMeeting's robots.txt said no, so I stopped my council data there instead of working around it.

## Conclusion

In Boulder, the City Council tends to raise town-gown issues before the local news does, especially on CU South. The news leads only when something sudden happens, like trouble on the Hill. CU is part of every town-gown issue, but it mostly follows on its own growth, at least in public. The news does not clearly adopt either side's language, partly because both sides already use the same words.

This project changed how I think about local news. I began expecting a newsroom that sets the agenda, and I found one that mostly keeps pace with city hall and arrives in force when an issue reaches the ballot. I do not see that as a bad thing, since it is probably what close coverage of a city council looks like.

There are still a few things I would want to look at. What did the council say about CU South in 2017 and 2018, the years my data is missing? Would sharper theme descriptions keep homelessness and election coverage out of CU South, and would that change the housing results? Does the pattern hold through 2026 if the council's newer meetings ever open to automated access? The first thing I would do next is fill in the missing 2017 and 2018 minutes, since that is when the CU South story really started.

I could not have gained this kind of clarity on the project without the guidance of my professor, who helped me narrow a project about every civic issue in Boulder down to the town-gown themes it ended up studying.

## References

- Boulder Reporting Lab. (2022, December 9). Map: How did your neighborhood vote for Boulder ballot measures in the 2022 election? https://boulderreportinglab.org/2022/12/09/map-how-did-your-neighborhood-vote-for-boulder-ballot-measures-in-the-2022-election/
- City of Boulder. CU South. https://bouldercolorado.gov/flood/cu-south
- City of Boulder. Boulder Valley Comprehensive Plan, 2015 Major Update. https://bouldercolorado.gov/media/800/download
