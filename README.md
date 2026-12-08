# aGenDa: Who Sets Boulder's Agenda?

**Joshua Romain** · INFO 4617 Web Data Science · Final Project

## Summary

When a town-gown issue (something between the City of Boulder and CU Boulder) comes up in Boulder, who brings it up first: the City Council, CU Boulder, or the local news? This is an agenda-setting question (McCombs & Shaw, 1972). I can't measure intent, but I can measure timing. I collected Boulder City Council signed minutes, Boulder Reporting Lab articles, and CU Boulder Today articles from January 2016 to November 2026. I filtered them down to town-gown items with keywords and embeddings, and compared each source's monthly attention to themes like student housing, CU South, University Hill and transportation, to see who rises first and who follows. I also measure framing: whether the news uses language closer to the city's or to CU's. I wrote five hypotheses before collecting any data. My revised proposal is in [proposal.md](proposal.md).

## Data

| Source | Where it came from | How I got it | What I have |
|---|---|---|---|
| Boulder City Council signed minutes (PDFs) | The city's Laserfiche archive, `documents.bouldercolorado.gov/WebLink`, starting from the Signed Minutes folder (ID 10888) | The same folder listing request (`GetFolderListing2`) from lab 9, then converted to text with Datalab | 188 meetings, split into 1,547 agenda items |
| Boulder Reporting Lab | `boulderreportinglab.org` | Its WordPress API (`/wp-json/wp/v2/posts`) | 1,921 articles, Oct 30, 2021 to Nov 2026 |
| CU Boulder Today | `colorado.edu/today` | Its sitemap (`/today/sitemap.xml`), since every article's link has its date in it | 3,135 articles, Jan 2016 to Nov 2026 |

**Gaps in the data:**

- The Reporting Lab's first articles are from October 30, 2021, so for 2016 to 2021 I can only compare the council and CU.
- The council minutes end on July 23, 2025. After that, meetings moved to OneMeeting, and its robots.txt doesn't allow automated access.
- The council minutes only have 5 meetings from 2016 and none from 2017 or 2018. The city's archive has those years, but they didn't make it through my download and conversion, so the council data is mostly 2019 to 2025.

The raw data isn't in this repo. The news and CU articles are copyrighted, and the PDFs and cache are too big (about 440 MB), so they stay on my computer. Running the notebooks recreates them.

## Methods

1. **Collect** (notebook 01). Download all three sources. Every request uses my User-Agent, checks robots.txt first, waits 2 seconds between requests (30 for the city's archive, because it stopped answering after about 15 fast requests in lab 9), and stops if it gets anything other than a 200. Everything is cached so nothing gets downloaded twice. For CU Boulder Today, I only download articles with a town-gown word in the link.
2. **Parse** (notebook 02). Convert the minutes to text with Datalab (`balanced` mode), take out the public comment sections, and split the minutes into agenda items. Each agenda item and each article counts as one item.
3. **Filter** (notebook 02). First, keywords that catch more than I need. Then embeddings: I embed a description of town-gown issues and every item, and keep the top quarter of items by similarity (0.362 or higher). That leaves 62 council items, 236 Reporting Lab articles and 609 CU articles.
4. **Themes** (notebook 03). Put each item in the closest of six themes I wrote before looking at the data. I also used k-means to see what groups the documents form on their own.
5. **Who goes first** (notebook 03). For each source and month, the share of that source's items on each theme. Then I shift one source's line by -3 to +3 months and see where it matches another source best. I also count what each source published around the big CU South decisions.
6. **Spikes** (notebook 03). Print everything from the three busiest months, in date order, to read who brought it up first.
7. **Framing** (notebook 03). For each Reporting Lab article, its similarity to the council's language minus its similarity to CU's, on the same theme, with bootstrap 95% confidence intervals.

**Embedding model:** I started with the free model from lab 13, but it was retired on November 23, 2026, and its replacement kept hitting the free daily limit. So I used Voyage AI's `voyage-4-lite` through OpenRouter, which is the embedding service Professor Keegan linked. It's paid, but it cost about 5 cents for about 2.4 million tokens. Every item uses the same model.

**Datalab:** 188 sets of minutes, 1,047 pages, about $4.17, inside the $10 free credit.

## Findings

| Hypothesis | Held? | What I found |
|---|---|---|
| **H1:** The council brings up housing rules and CU South first | No | The council led in 1 of 2 comparisons |
| **H2:** CU brings up its own growth and housing first | No | CU led in 0 of 2 comparisons |
| **H3:** The news brings up sudden events first (University Hill) | Yes | On University Hill, the news was about 2 months ahead of the council |
| **H4:** The news uses the city's language more than CU's | No | The framing score was +0.004 (95% CI -0.004 to +0.012), so no clear difference |
| **H5:** Housing is most of what all three sources talk about | Yes | Housing themes were 98% of council items, 87% of Reporting Lab articles and 80% of CU articles |

- **Across all town-gown items, the council was about 2 months ahead of the news**, and CU was about 3 months ahead of the news. The correlations are weak to moderate (0.36 and 0.14), so this is a pattern, not proof.
- **On CU South, the council and CU moved together**, and both were ahead of the news.
- **The news doesn't clearly sound more like the city or like CU.** The council's and CU's language on CU South were already very similar (0.77), which leaves little room to tell them apart.

Full results are in `03_analysis.ipynb`, and the written analysis is in [report.md](report.md).

## How to reproduce

1. **Get the code.** Clone or download this repo.
2. **Install the packages:**
   ```
   pip install -r requirements.txt
   ```
3. **Get two API keys:** one from [Datalab](https://www.datalab.to) and one from [OpenRouter](https://openrouter.ai). The embedding model is paid, so add a few dollars of OpenRouter credit.
4. **Add the keys.** Make a file called `.env` in the project folder with these two lines:
   ```
   DATALAB_KEY=your-datalab-key
   OPENROUTER_KEY=your-openrouter-key
   ```
   `.env` is in `.gitignore`, so it never gets uploaded. Never type a key into a notebook cell, because it would be saved in the notebook.
5. **Open Jupyter from the project folder** and run the notebooks in order, each one top to bottom:
   1. `01_collect.ipynb` downloads everything. The first run takes about 3.5 hours because of the 30 second wait for the city's archive. If it stops, run it again and it skips what's already saved.
   2. `02_parse_and_filter.ipynb` converts the PDFs and filters to town-gown items.
   3. `03_analysis.ipynb` does the analysis and saves tables and charts to `data/out/`.

`common.py` has the settings and helper functions all three notebooks use.

## Ethics

- The council minutes are public records under the Colorado Open Records Act.
- The news and CU articles are copyrighted, so their text only stays in my local cache and is only used to make embeddings. This repo only has dates, titles, links, counts and scores.
- I take out the public comment sections from the minutes before analyzing anything, and the printout of the biggest spikes skips lines that name public hearing speakers.
- Reporters' bylines and people quoted in articles aren't stored.
- Every Datalab and OpenRouter call is logged, and each conversion's cost is recorded.

## Limitations

- Timing shows who brought something up first, not who caused the others to talk about it.
- The news only starts in November 2021, and the council data is mostly 2019 to 2025.
- Some items ended up in the wrong theme. Some homelessness and ADU stories ended up under CU South or campus growth, and the housing and rentals theme only got 2 items. The k-means groups were also weak (silhouette 0.067).
- Public comment sections are removed, but some public hearing testimony may still be counted in the council items.
- Similarity measures the words being used, not whether something agrees (in lab 13 a sentence and its opposite scored 0.984). So the framing score shows whose words the news uses, not whose side it's on.
- I only downloaded CU articles with certain words in their link, so I could have missed some.
