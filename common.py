"""Settings and helper functions I use in all three notebooks.

These follow what we did in the labs: my User-Agent on every request, checking robots.txt with parse()
(lab 2), waiting between requests, stopping if a server sends anything but a 200, saving pages before
parsing them (lab 6), and reading API keys from the environment or getpass so they're never printed (lab 13).
"""
import os
import json
import time
import hashlib
import datetime as dt
from getpass import getpass
from pathlib import Path
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import numpy as np
import requests

# ---- settings
# my User-Agent (the book's format from lab 2), sent with every request
CLIENT = "WebDataScience/1.0 (joro6746@colorado.edu)"
HEADERS = {"User-Agent": CLIENT}

DATA = Path("data")
for sub in ["cache", "pdfs", "datalab", "embeddings", "interim", "out", "hand_check"]:
    (DATA / sub).mkdir(parents=True, exist_ok=True)

START, END = "2016-01-01", "2026-11-30"   # through the last full month before I collected

# seconds to wait between requests to the same site. The city's archive stopped answering after
# about 15 fast requests in lab 9, so it gets 30 seconds like the book uses
PAUSE = 2
CITY_HOST = "documents.bouldercolorado.gov"
CITY_PAUSE = 30

# the city's server fails Python's normal certificate check, so I use the book's certificate file
# instead of verify=False (lab 9)
BOOK_DATA = "https://raw.githubusercontent.com/cuinfoscience/Web-Data-Science-Book/main/data/ch-09/"

# ---- what my project is about: town-gown issues
# my description of a town-gown issue, which the embedding filter compares every item to
# (Professor Keegan suggested focusing on town-gown issues)
FOCUS_QUERY = (
    "Issues between the City of Boulder and the University of Colorado Boulder: student housing, rentals and "
    "occupancy limits, rents and affordable or attainable housing near campus, university-built housing and "
    "enrollment growth, the CU South annexation, South Boulder Creek flood mitigation and housing on CU South, "
    "University Hill and the neighborhoods where students live, parties and policing of students, transportation "
    "and parking between campus and the city, and agreements between the city and the university."
)

# the themes I expect to see, written before looking at the data (my hypotheses use these).
# notebook 03 also finds themes from the documents on their own and compares them to these
TOPICS = {
    "housing_rentals":   "Student rentals, occupancy limits on unrelated people, rental licensing, rents and affordable housing near campus.",
    "campus_growth":     "CU Boulder's enrollment growth, university-built housing and residence halls, new campus buildings and construction.",
    "cu_south":          "CU South: annexation of university land, South Boulder Creek flood mitigation, open space and housing on the site, the ballot measures.",
    "university_hill":   "University Hill and nearby neighborhoods: parties, riots, noise and nuisance enforcement, policing of students.",
    "transportation":    "Transportation, parking, transit passes, bike lanes and roads between campus and the city.",
    "city_cu_relations": "Formal agreements, partnerships and negotiations between the city and the university.",
}

# big CU South decisions, drawn as lines on the charts
MILESTONES = {
    "2017-07-11": "Council approves comprehensive plan update and CU South guiding principles",
    "2021-09-21": "Council approves CU South annexation, 6-1",
    "2021-11-02": "Ballot Measure 302 vote",
    "2022-11-08": "Ballot Measure 2F (repeal of annexation) fails, 54-46",
}

# ---- my hypotheses (written before collecting data)
# for the timing ones: "leader" is the source I expect to go first, "others" are the sources I compare it to,
# and "topics" are the themes it's about
HYPOTHESES = {
    "H1": {"text": "The council sets the agenda on housing rules and CU South", "kind": "lag",
           "leader": "council", "others": ["news", "cu"], "topics": ["housing_rentals", "cu_south"]},
    "H2": {"text": "CU sets the agenda on its own growth and housing", "kind": "lag",
           "leader": "cu", "others": ["council", "news"], "topics": ["campus_growth"]},
    "H3": {"text": "The news sets the agenda on sudden events (University Hill)", "kind": "lag",
           "leader": "news", "others": ["council"], "topics": ["university_hill"]},
    "H4": {"text": "The news follows the city's framing, not CU's", "kind": "framing"},
    "H5": {"text": "Housing themes make up most town-gown items in every source", "kind": "share",
           "topics": ["housing_rentals", "campus_growth", "cu_south"]},
}

# ---- API keys (lab 13)
def get_key(name):
    """Get a key from the environment, or ask for it with getpass if it isn't set. Never prints it."""
    if not os.environ.get(name):
        os.environ[name] = getpass(f"{name} isn't set. Paste it here: ")
    return os.environ[name]

# ---- stop on errors (labs 6 and 10)
def check_status(response, allowed=(200,)):
    """Stop if the status isn't 200, and show what the server said (and how long to wait after a 429)."""
    if response.status_code not in allowed:
        wait = response.headers.get("Retry-After", "a few")
        raise RuntimeError(f"Got {response.status_code}, not 200. A 429 asks you to wait "
                           f"{wait} seconds (Retry-After). {response.text[:200]}")

# ---- robots.txt (lab 2)
_robots = {}

def robots_ok(url):
    """Check if robots.txt lets me fetch this url. I get the file with my headers and use parse(), not read().
    No robots.txt (404) means no rules. I save each one to data/out/ so I have a record of what it said."""
    host = urlparse(url).netloc
    if host not in _robots:
        robots = requests.get(f"https://{host}/robots.txt", headers=HEADERS, timeout=30, **city_verify(host))
        lines = robots.text.splitlines() if robots.status_code == 200 else []
        (DATA / "out" / f"robots_{host}.txt").write_text(robots.text if lines else f"({robots.status_code}: no rules)")
        host_rp = RobotFileParser()
        host_rp.parse(lines)
        _robots[host] = host_rp
    return _robots[host].can_fetch(CLIENT, url)

# ---- the city's certificate file (lab 9)
def city_verify(host):
    """Use the certificate file for the city's server, and nothing extra for other sites."""
    if host != CITY_HOST:
        return {}
    bundle = DATA / "cache" / "boulder-ca-bundle.pem"
    if not bundle.exists():
        response = requests.get(BOOK_DATA + "boulder-ca-bundle.pem", headers=HEADERS, timeout=30)
        check_status(response)
        bundle.write_bytes(response.content)
    return {"verify": str(bundle)}

# ---- downloading politely and saving everything (labs 2, 6, 7)
_last_request = {}

def wait_turn(host):
    """Wait until enough time has passed since my last request to this site."""
    pause = CITY_PAUSE if host == CITY_HOST else PAUSE
    wait = pause - (time.time() - _last_request.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    _last_request[host] = time.time()

def polite_get(url, params=None, binary=False, stop_codes=()):
    """Download a url after checking robots.txt and waiting. Saves the answer to data/cache/ so it's never
    downloaded twice. Stops on anything but a 200, except codes in stop_codes, which return None."""
    full = requests.Request("GET", url, params=params).prepare().url
    path = DATA / "cache" / (hashlib.sha1(full.encode()).hexdigest() + (".bin" if binary else ".txt"))
    if path.exists():
        return path.read_bytes() if binary else path.read_text()
    if not robots_ok(full):
        raise RuntimeError(f"robots.txt disallows {full}")
    host = urlparse(full).netloc
    wait_turn(host)
    response = requests.get(full, headers=HEADERS, timeout=60, **city_verify(host))
    if response.status_code in stop_codes:
        return None
    check_status(response)
    if binary:
        path.write_bytes(response.content)
        return response.content
    path.write_text(response.text)
    return response.text

# ---- log of every API call (lab 13)
API_LOG = DATA / "out" / "api_log.jsonl"

def log_api(service, request, response_summary):
    with API_LOG.open("a") as f:
        f.write(json.dumps({"time_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "service": service,
                            "request": request, "response": response_summary}) + "\n")

# ---- embeddings (lab 13)
OPENROUTER_BASE = "https://openrouter.ai/api/v1"
# lab 13's free model was retired Nov 23, 2026, and its replacement hit the free daily limit, so I use a paid model 
EMBEDDER = "mongodb/voyage-4-lite"

def embed(texts, cache_name="misc", batch=20, max_chars=8000):
    """Get an embedding for each text from OpenRouter, 20 at a time with a pause, like lab 13.
    Each vector is scaled to length 1 so a @ b is the cosine similarity. Saved so nothing is sent twice."""
    cache = DATA / "embeddings" / f"{cache_name}.json"
    store = json.loads(cache.read_text()) if cache.exists() else {}
    texts = [t[:max_chars] for t in texts]
    keys = [hashlib.sha1((EMBEDDER + t).encode()).hexdigest() for t in texts]
    todo = [(k, t) for k, t in zip(keys, texts) if k not in store]
    if todo:
        openrouter_headers = {"Authorization": f"Bearer {get_key('OPENROUTER_KEY')}", **HEADERS}
        for start in range(0, len(todo), batch):
            chunk = todo[start:start + batch]
            batch_body = {"model": EMBEDDER, "input": [t for _, t in chunk]}
            batch_response = requests.post(f"{OPENROUTER_BASE}/embeddings", json=batch_body,
                                           headers=openrouter_headers, timeout=120)
            check_status(batch_response)
            answer = batch_response.json()
            if answer.get("error"):
                raise RuntimeError(f"OpenRouter: {answer['error']}")
            for (k, _), item in zip(chunk, answer["data"]):
                store[k] = item["embedding"]
            log_api("openrouter-embeddings", {"model": EMBEDDER, "texts": len(chunk)}, {"usage": answer.get("usage")})
            cache.write_text(json.dumps(store))
            time.sleep(1)
    vectors = np.array([store[k] for k in keys], dtype=float)
    return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)
