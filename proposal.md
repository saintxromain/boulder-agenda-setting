# aGenDa: Who Sets Boulder's Agenda? Town-Gown Issues in the News, at CU Boulder, and on City Council

**Joshua Romain** · Final Project Proposal (revised) · INFO 4617 Web Data Science

> This is my proposal from October 25, 2026, revised after Professor Keegan's comments. The main changes: I narrowed it to town-gown issues, added a filtering step, switched from pdfplumber to Datalab, switched from word counts to Voyage AI embeddings, added framing, wrote my hypotheses down first, and widened the years to 2016–2026.

## 1. Research question

**When a town-gown issue comes up in Boulder, who brings it up first: the City Council, CU Boulder, or the local news? Who follows who, and whose language does the news use?**

By town-gown issues I mean things between the City of Boulder and CU Boulder: student housing and rentals, CU's growth and the housing it builds, CU South, University Hill, transportation between campus and the city, and city/CU agreements.

This is an agenda-setting question (McCombs & Shaw, 1972), the idea that news coverage shapes which issues people and officials pay attention to. I can't measure intent, but I can measure timing: whose attention to an issue goes up first. I can also measure framing: whether the news ends up sounding more like the city or like CU.

### Hypotheses

I wrote these down before collecting any data.

- **H1:** The council brings up housing rules and CU South first.
- **H2:** CU brings up its own growth and housing first.
- **H3:** The news brings up sudden events first (like things on University Hill).
- **H4:** The news uses the city's language more than CU's.
- **H5:** Housing is most of what all three sources talk about.

**What would surprise me:** the news trailing the council on every theme, which would mean local news mostly reports on the city's schedule; the news sounding like CU; or a theme I didn't expect showing up in the documents.

### Who would care

- **Boulder Reporting Lab and other newsrooms:** does their coverage drive city business, or follow it?
- **City council members and staff:** what gets on the agenda, and who brings it there?
- **CU Boulder's government relations office and student government:** how much does the university shape city decisions that affect students?
- **Researchers** studying agenda-setting in college towns, where local news is shrinking.

## 2. Data sources and method

| Source | URL | How I collect it | Covers |
|---|---|---|---|
| Boulder City Council signed minutes (PDF) | <https://documents.bouldercolorado.gov/WebLink/> | The city's Laserfiche archive, starting from the Signed Minutes folder (10888), with the same folder listing request as lab 9. Converted to text with **Datalab** (week 13). | Jan 2016 – Jul 2025 |
| Boulder Reporting Lab | <https://boulderreportinglab.org> | WordPress API (`/wp-json/wp/v2/posts`) | Its first articles, Oct 30, 2021 – Nov 2026 |
| CU Boulder Today | <https://www.colorado.edu/today> | The sitemap, since every article's URL has its date in it | Jan 2016 – Nov 2026 |

**Why these years:** CU South's current story starts with the Boulder Valley Comprehensive Plan update. The council approved the CU South Guiding Principles on July 11, 2017, and the annexation on September 21, 2021, followed by ballot measures in 2021 and 2022. Starting in 2016 covers the lead-up to all of that.

**Limits on the years:**
- Boulder Reporting Lab's first articles are from October 30, 2021, so for 2016–2021 I can only compare the council and CU.
- The council minutes end in July 2025. After that, meetings moved to OneMeeting, and its robots.txt doesn't allow automated access.

### Filtering step

Eleven years of three sources is thousands of documents, so I narrow them down:

1. **CU Boulder Today:** I only download articles whose URL has town-gown words in it (city, housing, Hill, police, annexation, parking, and so on).
2. **Keywords:** a first pass that catches more than I need.
3. **Embeddings:** I rank each item by how similar it is to a description of town-gown issues, and pick the cut-off that best matches my own hand labels, with its precision and recall.

### Analysis

1. **Parse:** convert the minutes with Datalab, remove public comment sections, and split the minutes into agenda items. Each agenda item counts as one item, and each article is one item. I check a sample of conversions against the PDFs by hand.
2. **Themes:** put each item in the closest of my expected themes. I also use k-means to see what groups the documents form on their own, and compare them with my themes.
3. **Who's first:** for each source and theme, the monthly share of items, compared at lags of −3 to +3 months. I also look at what each source was doing around the big CU South decisions.
4. **Spikes:** read the three biggest months by hand to see if the timing holds up.
5. **Framing:** for each news article, how close it is to the council's language minus how close it is to CU's on the same theme, with bootstrap confidence intervals.

Embeddings use Voyage AI's `voyage-4-lite` model through OpenRouter, which is the embedding service Professor Keegan linked. I started with the free model from lab 13, but it was retired on November 23, 2026, and its replacement hit the free daily limit, so I switched to this paid one. Every item uses the same model, since vectors from different models can't be compared.

## 3. Ethics and feasibility

**Terms of service and robots.txt**

- The council minutes are public records under the Colorado Open Records Act.
- The news and CU articles are copyrighted. Their text only stays in my local cache, which is in `.gitignore`, and is only used to make embeddings. The repo only has dates, titles, URLs, counts and scores.
- I check each site's robots.txt before anything else, parse it with `RobotFileParser.parse()` (per chapter 2), and save the results in `data/out/`.

**Server load**

- Every request sends `User-Agent: WebDataScience/1.0 (INFO 4617 student project; joro6746@colorado.edu)`.
- I wait 2 seconds between requests, and 30 seconds for the city's archive, because it stopped answering after about 15 fast requests in lab 9.
- Everything is cached so nothing is downloaded twice. I stop if I get anything other than a 200.

**Personal information**

- Council members and staff appear by name in their official roles, but my analysis is about issues, not people.
- I remove the public comment sections from the minutes before analyzing anything, so members of the public aren't stored.
- Reporters' bylines and people quoted in articles aren't stored.

**AI services**

- Every Datalab and OpenRouter call is logged in `data/out/api_log.jsonl`, and each conversion's cost is in `data/out/datalab_manifest.csv`.
- The notebook stops at $9 so I stay inside Datalab's $10 free credit. Converting 188 sets of minutes (1,047 pages) cost about $4.17.
- The paid embedding model cost about 5 cents for about 2.4 million tokens.
- API keys are read from the environment or typed in with `getpass`, never saved in the notebooks.

**Biggest risk and fallback**

The biggest risk is the city's archive: it's slow (30 seconds a request), and older minutes may be scanned. Datalab handles scanned pages. If I run out of time or credit, I'll cut the number of years or the number of CU articles. I won't drop CU, since it's part of every question now.
