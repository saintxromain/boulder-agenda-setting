# aGenDa: Who Sets Boulder's Agenda?

Joshua Romain, INFO 4617 Web Data Science, Final Project

## Summary

This project asks who brings up town-gown issues first in Boulder, the City Council, CU Boulder or the local news. Town-gown issues are the ones that sit between the city and the university, like student housing, the Hill and the CU South land south of town. I cannot measure why someone raised an issue, but I can measure when they raised it. I collected Boulder City Council signed minutes, Boulder Reporting Lab articles and CU Boulder Today articles from January 2016 to November 2026. I filtered them down to town-gown items with keywords and embeddings, then compared each source's monthly attention to each theme to see who rises first and who follows. I also looked at framing, meaning whether the news uses language closer to the city's or to CU's. I wrote five hypotheses before collecting any data, and my revised proposal is in [proposal.md](proposal.md). The full write-up is in [report.md](report.md).

## Data

| Source | Where it came from | How I got it | What I have |
|---|---|---|---|
| Boulder City Council signed minutes (PDFs) | The city's Laserfiche archive at `documents.bouldercolorado.gov/WebLink`, starting from the Signed Minutes folder (ID 10888) | The same folder listing request (`GetFolderListing2`) from lab 9, then converted to text with Datalab | 188 meetings, split into 1,547 agenda items |
| Boulder Reporting Lab | `boulderreportinglab.org` | Its WordPress API (`/wp-json/wp/v2/posts`) | 1,921 articles, Oct 30, 2021 to Nov 2026 |
| CU Boulder Today | `colorado.edu/today` | Its sitemap (`/today/sitemap.xml`), since every article's link has its date in it | 3,135 articles, Jan 2016 to Nov 2026 |

The three sources do not cover the same years. The Reporting Lab's first articles are from October 30, 2021, so for 2016 to 2021 I can only compare the council and CU. The council minutes end on July 23, 2025, when meetings moved to OneMeeting, and its robots.txt does not allow automated access. The council minutes also have only 5 meetings from 2016 and none from 2017 or 2018. The city's archive has those years, but they did not make it through my download and conversion, so the council data is mostly 2019 to 2025.

The raw data is not in this repo. The news and CU articles are copyrighted, and the PDFs and cache are too big at about 440 MB, so they stay on my computer. Running the notebooks recreates them.

## Methods

1. **Collect (notebook 01).** I downloaded all three sources. Every request uses my User-Agent, checks robots.txt first and stops if it gets anything other than a 200. I wait 2 seconds between requests, and 30 seconds for the city's archive, because it stopped answering after about 15 fast requests in lab 9. Everything is cached so nothing gets downloaded twice. For CU Boulder Today, I only downloaded articles with a town-gown word in the link.
2. **Parse (notebook 02).** I converted the minutes to text with Datalab in `balanced` mode, took out the public comment sections and split the minutes into agenda items. Each agenda item and each article counts as one item.
3. **Filter (notebook 02).** The first pass uses keywords and is meant to catch more than I need. The second pass embeds a description of town-gown issues along with every item, then keeps the top quarter of items by similarity, which is 0.362 or higher. That leaves 62 council items, 236 Reporting Lab articles and 609 CU articles.
4. **Themes (notebook 03).** Each item goes to the closest of six themes I wrote before looking at the data. I also used k-means to see what groups the documents form on their own.
5. **Who goes first (notebook 03).** For each source and month, I found the share of that source's items on each theme. Then I shifted one source's line up to 3 months in either direction to see where it best matches another source. I also counted what each source published around the big CU South decisions.
6. **Spikes (notebook 03).** The notebook prints everything from the three busiest months in date order, so I could read who brought each issue up first.
7. **Framing (notebook 03).** Each Reporting Lab article gets a score equal to its similarity to the council's language minus its similarity to CU's on the same theme, with bootstrap 95% confidence intervals.

I started with the free embedding model from lab 13, but it was retired on November 23, 2026, and its replacement kept hitting the free daily limit. I switched to Voyage AI's paid `voyage-4-lite` through OpenRouter, which cost about 5 cents for about 2.4 million tokens. Every item uses the same model. Datalab converted 188 sets of minutes, or 1,047 pages, for about $4.17, which stayed inside the $10 free credit.

## Findings

| | Hypothesis | Held? | What I found |
|---|---|---|---|
| H1 | The council brings up housing rules and CU South first | No | The council led in 1 of 2 comparisons |
| H2 | CU brings up its own growth and housing first | No | CU led in 0 of 2 comparisons |
| H3 | The news brings up sudden events first, like trouble on the Hill | Yes | On the Hill, the news was about 2 months ahead of the council |
| H4 | The news uses the city's language more than CU's | No | The framing score was +0.004 (95% CI -0.004 to +0.012), so there was no clear difference |
| H5 | Housing is most of what all three sources talk about | Yes | Housing themes were 98% of council items, 87% of Reporting Lab articles and 80% of CU articles |

Across all town-gown items, the council was about 2 months ahead of the news, and CU was about 3 months ahead of the news. The correlations are weak to moderate, between 0.14 and 0.36, so I treat this as a pattern rather than proof. On CU South, the council and CU moved together, and both were ahead of the news. The news does not clearly sound more like the city or more like CU, partly because the council and CU already use very similar language on CU South, with a similarity of 0.77.

Full results are in `03_analysis.ipynb`, and the written analysis is in [report.md](report.md).

## How to reproduce

1. Clone or download this repo.
2. Install the packages.
   ```
   pip install -r requirements.txt
   ```
3. Get two API keys, one from [Datalab](https://www.datalab.to) and one from [OpenRouter](https://openrouter.ai). The embedding model is paid, so add a few dollars of OpenRouter credit.
4. Make a file called `.env` in the project folder with these two lines.
   ```
   DATALAB_KEY=your-datalab-key
   OPENROUTER_KEY=your-openrouter-key
   ```
   The `.env` file is in `.gitignore`, so it never gets uploaded. Never type a key into a notebook cell, because it would be saved in the notebook.
5. Open Jupyter from the project folder and run the notebooks in order, each one top to bottom.
   1. `01_collect.ipynb` downloads everything. The first run takes about 3.5 hours because of the 30 second wait for the city's archive. Running it again after a stop skips anything already saved.
   2. `02_parse_and_filter.ipynb` converts the PDFs and filters everything down to town-gown items.
   3. `03_analysis.ipynb` runs the analysis and saves tables and charts to `data/out/`.

The file `common.py` has the settings and helper functions that all three notebooks use.

## Ethics

The council minutes are public records under the Colorado Open Records Act. The news and CU articles are copyrighted, so their text only stays in my local cache and is only used to make embeddings. This repo only has dates, titles, links, counts and scores. I took out the public comment sections from the minutes before analyzing anything, and the printout of the busiest months skips lines that name public hearing speakers. Reporters' bylines and the names of people quoted in articles are not stored. Every Datalab and OpenRouter call is logged, along with the cost of each conversion.

## Limitations

- Timing shows who brought something up first, not who caused the others to talk about it.
- The news only starts in November 2021, and the council data is mostly 2019 to 2025.
- Some items ended up in the wrong theme. A few homelessness and ADU stories landed under CU South or campus growth, and the housing and rentals theme only got 2 items. The k-means groups were also weak, with a silhouette score of 0.067.
- Public comment sections are removed, but some public hearing testimony may still be counted in the council items.
- Similarity measures the words being used, not whether a text agrees with one side. In lab 13, a sentence and its opposite scored 0.984, so the framing score shows whose words the news uses rather than whose side it takes.
- I only downloaded CU articles with certain words in their link, so I could have missed some.
