#!/usr/bin/env python3
"""
Daily job scan orchestrator, run by .github/workflows/daily-scan.yml.

Searches job sites via the Tavily Search API (avoids the 403 bot-blocking
that direct scraping of LinkedIn/Greenhouse/Lever/AllJobs ran into), uses
GPT-4o to extract clean structured fields from noisy search snippets and to
judge the qualitative fit signals (physical product, Europe customers,
growth stage, German language), then hands off to job_scraper.py for the
deterministic filtering/dedup/scoring/persistence logic already used by the
repo's Claude trigger (senior exclusion, location allow-list, CS/Ops
classification, seen_jobs.json bookkeeping). A final liveness check
(is_job_closed) then drops any of the shortlisted jobs that are no longer
accepting applications, via a direct HTTP GET (not a paid API call).

This runs on GitHub Actions rather than the Claude scheduled trigger because
the trigger's sandboxed environment blocks git pushes carrying an embedded
credential — GitHub Actions' own encrypted Secrets don't hit that
restriction.

Requires TAVILY_API_KEY and OPENAI_API_KEY in the environment.
"""

import hashlib
import html
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from urllib.parse import urlparse

import requests
from tavily import TavilyClient
from openai import OpenAI

import job_scraper as js

SOURCE_DOMAINS = {
    "linkedin": ["linkedin.com/jobs"],
    "alljobs": ["alljobs.co.il"],
    "gotfriends": ["gotfriends.co.il"],
    "nisha": ["nisha.co.il"],
    "secret_tel_aviv": ["secrettelaviv.com"],
    "greenhouse_lever": ["boards.greenhouse.io", "job-boards.greenhouse.io", "jobs.lever.co"],
    "jobify": ["jobify360.co.il/jobs"],
    "ashby": ["jobs.ashbyhq.com"],
}

# Greenhouse/Lever are read straight from the companies' official job-board
# APIs (fetch_company_boards) - complete and Israel-filtered, unlike a web
# search of the whole global board - so they get no per-category Tavily
# queries any more. They stay in the German/EdTech queries, which can surface
# companies not on our list.
NO_TAVILY_CATEGORY_QUERIES = {"greenhouse_lever", "jobify"}  # jobify: see fetch_jobify

# Hebrew-language sites get an extra query per category with Hebrew titles.
HEBREW_SOURCES = {"alljobs"}


def log(msg):
    print(msg, file=sys.stderr)


def load_config():
    config = js.load_json(js.CONFIG_FILE)
    if not config:
        log("config.json missing or empty — cannot build search queries.")
        sys.exit(1)
    return config


# Tavily free plan = 1,000 credits/month; advanced search costs 2. One query per
# source+category (all terms OR-ed: 3 sources x 2 = 6) + 2 Hebrew AllJobs + 2
# German + 1 EdTech = 11 queries (22 credits) + Jobify extract (~5) ~ 810/month. Lower TERMS_PER_QUERY for more, narrower queries (costs more).
TERMS_PER_QUERY = 10
GERMAN_QUERIES = 2


def build_queries(config):
    # Tavily is a semantic search API, not a literal search-operator engine -
    # domain scoping must go through include_domains, not a "site:" token in
    # the query text (which Tavily would just treat as ordinary words).
    queries = []
    sources = config.get("sources", {})
    search_terms = config.get("search_terms", {})
    for source, enabled in sources.items():
        if not enabled or source not in SOURCE_DOMAINS or source in NO_TAVILY_CATEGORY_QUERIES:
            continue
        domains = SOURCE_DOMAINS[source]
        category_terms = list(search_terms.items())
        if source in HEBREW_SOURCES:
            hebrew = config.get("search_terms_hebrew", {})
            category_terms += [(c, t) for c, t in hebrew.items() if isinstance(t, list)]
        for category, terms in category_terms:
            # All terms are searched (the old terms[:4] silently dropped the
            # Hebrew ones), in groups of 3 so each query stays focused and
            # returns different top results than a single giant OR query.
            for i in range(0, len(terms), TERMS_PER_QUERY):
                term_clause = " OR ".join(f'"{t}"' for t in terms[i:i + TERMS_PER_QUERY])
                suffix = "דרושים" if re.search(r"[֐-׿]", term_clause) else "job Israel"
                queries.append((category, f"{term_clause} {suffix}", domains))

    german_cfg = config.get("german_preference", {})
    if german_cfg.get("enabled"):
        all_domains = sorted({d for s, ds in SOURCE_DOMAINS.items() if sources.get(s) for d in ds})
        for term in german_cfg.get("search_terms", [])[:GERMAN_QUERIES]:
            queries.append(("cs", f'"{term}" customer success OR account executive OR account manager Israel jobs', all_domains))

    edtech_cfg = config.get("edtech", {})
    if edtech_cfg.get("enabled"):
        # EdTech companies: roles are the same CS / AE-AM / pre-sales ones, so they
        # classify into the existing buckets; only the company domain differs.
        all_domains = sorted({d for s, ds in SOURCE_DOMAINS.items() if sources.get(s) for d in ds})
        topic = " OR ".join(f'"{t}"' for t in edtech_cfg.get("search_terms", []))
        roles = "customer success OR account manager OR account executive OR pre-sales"
        queries.append(("cs", f"({topic}) ({roles}) Israel jobs", all_domains))

    return queries


# Job boards rank listing/search/category pages highly for generic queries,
# but those aren't linkable to a single job — filter them out before they
# ever reach GPT so extraction isn't wasted judging pages with no real URL
# to give the candidate.
LISTING_PAGE_PATTERNS = [
    re.compile(r"SearchResults(Guest)?\.aspx", re.I),
    re.compile(r"SalaryCompound", re.I),
    re.compile(r"[?&]page=\d+"),
    re.compile(r"/jobs/search", re.I),
    re.compile(r"/jobs/collections", re.I),
    re.compile(r"linkedin\.com/jobs/?(\?.*)?$", re.I),
]


def looks_like_listing_page(url: str) -> bool:
    return any(p.search(url) for p in LISTING_PAGE_PATTERNS)


def source_for_url(url: str) -> str:
    # Derived from the URL's own domain rather than left to GPT to guess -
    # a source label is now part of the dedup ID (see stable_id), so it must
    # be deterministic across runs regardless of how GPT phrases things.
    for source, domains in SOURCE_DOMAINS.items():
        if any(d in url for d in domains):
            return source
    return "unknown"


def search_jobs(tavily, queries):
    raw_hits = {}
    skipped_listing = 0
    failed_queries = 0
    for category, query, domains in queries:
        try:
            resp = tavily.search(
                query=query,
                include_domains=domains,
                max_results=12,
                search_depth="advanced",
                time_range="month",  # only recent postings; old ones are mostly closed/seen
            )
        except Exception as e:
            log(f"Tavily search failed for query {query!r}: {e}")
            failed_queries += 1
            continue
        for r in resp.get("results", []):
            url = r.get("url")
            if not url or url in raw_hits:
                continue
            if looks_like_listing_page(url):
                skipped_listing += 1
                continue
            raw_hits[url] = {
                "url": url,
                "title": r.get("title", ""),
                "content": (r.get("content") or "")[:1000],
                "source_key": source_for_url(url),
            }

    hits = list(raw_hits.values())
    domain_counts = {}
    for h in hits:
        domain = urlparse(h["url"]).netloc
        domain_counts[domain] = domain_counts.get(domain, 0) + 1
    log(f"Skipped {skipped_listing} listing/search-result pages.")
    log(f"Remaining hits by domain: {domain_counts}")
    return hits, failed_queries


def _html_to_text(raw: str) -> str:
    text = html.unescape(html.unescape(raw or ""))  # Greenhouse double-escapes
    text = re.sub(r"<(br|/p|/li|/h\d)[^>]*>", "\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"[ \t\r\f\v]+", " ", re.sub(r"\n\s*\n+", "\n", text)).strip()


def _board_get(url):
    try:
        resp = requests.get(url, timeout=15)
        resp.raise_for_status()
        return resp.json()
    except (requests.RequestException, ValueError) as e:
        log(f"Company board fetch failed for {url}: {e}")
        return None


def _wanted(title, location):
    # Pre-filter on the structured fields BEFORE any GPT call: these boards
    # list every role worldwide (engineering, finance, US offices...), and only
    # the few Israel-based CS/AE/pre-sales ones are worth reading in full.
    return (js.has_israel_signal(location) and js.classify_job(title) is not None
            and not js.is_senior(title))


def fetch_company_boards(config):
    """Every open role at the companies listed in config.json's company_boards,
    read from their official public job-board APIs (free, no Tavily credits).
    Returns hits in the same shape as search_jobs, plus trusted structured
    fields (company/title/location) that override GPT's guesses later."""
    boards = config.get("company_boards", {})
    hits = []
    per_board = {}

    for token in boards.get("greenhouse", []):
        data = _board_get(f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs")
        if not data:
            continue
        for j in data.get("jobs", []):
            title, location = j.get("title", ""), (j.get("location") or {}).get("name", "")
            if not _wanted(title, location):
                continue
            detail = _board_get(f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs/{j['id']}") or {}
            hits.append({
                "url": j.get("absolute_url", ""), "title": title,
                "content": _html_to_text(detail.get("content", ""))[:2500],
                "source_key": "greenhouse_lever",
                "structured": {"company": j.get("company_name") or token, "title": title,
                               "location": location, "source": "Greenhouse"},
            })
            per_board[token] = per_board.get(token, 0) + 1

    for token in boards.get("lever", []):
        data = _board_get(f"https://api.lever.co/v0/postings/{token}?mode=json")
        if not isinstance(data, list):
            continue
        for j in data:
            cats = j.get("categories") or {}
            location = ", ".join(filter(None, [cats.get("location", "")] + (cats.get("allLocations") or [])
                                        + [j.get("country") == "IL" and "Israel" or ""]))
            title = j.get("text", "")
            if not _wanted(title, location):
                continue
            hits.append({
                "url": j.get("hostedUrl", ""), "title": title,
                "content": (j.get("descriptionPlain") or "")[:2500],
                "source_key": "greenhouse_lever",
                "structured": {"company": token.capitalize(), "title": title,
                               "location": cats.get("location", "") or location, "source": "Lever"},
            })
            per_board[token] = per_board.get(token, 0) + 1

    for token in boards.get("ashby", []):
        data = _board_get(f"https://api.ashbyhq.com/posting-api/job-board/{token}")
        if not data:
            continue
        for j in data.get("jobs", []):
            if j.get("isListed") is False:
                continue
            addr = ((j.get("address") or {}).get("postalAddress") or {})
            location = ", ".join(filter(None, [j.get("location", ""), addr.get("addressCountry", "")]
                                        + [s.get("location", "") for s in j.get("secondaryLocations") or []]))
            title = j.get("title", "")
            if not _wanted(title, location):
                continue
            hits.append({
                "url": j.get("jobUrl", ""), "title": title,
                "content": (j.get("descriptionPlain") or _html_to_text(j.get("descriptionHtml", "")))[:2500],
                "source_key": "ashby",
                "structured": {"company": token.capitalize(), "title": title,
                               "location": (j.get("location") or "").strip() or location, "source": "Ashby"},
            })
            per_board[token] = per_board.get(token, 0) + 1

    hits = [h for h in hits if h["url"]]
    log(f"Company boards: {len(hits)} Israel CS/AE/pre-sales roles {per_board}")
    return hits


JOBIFY_JOB_URL = re.compile(
    r"\[([^\]\n]{3,160})\]\(((?:https://jobify360\.co\.il)?/jobs/[A-Za-z0-9_\-]+-(?:in|id|vip|emp))\)")
JOBIFY_JSONLD_ITEM = re.compile(
    r'"url"\s*:\s*"(https://jobify360\.co\.il/jobs/[A-Za-z0-9_\-]+-(?:in|id|vip|emp))"\s*,\s*"name"\s*:\s*"([^"]{3,160})"')
JOBIFY_DETAIL_CAP = 15  # job pages read per day (5 pages = 1 Tavily credit)


def fetch_jobify(tavily, config, seen_ids):
    """Jobify's role pages ("Customer Success Manager" etc.) list its current
    jobs for that role - far more than the ~20 random Jobify pages a web search
    returns. Read through Tavily Extract (Tavily's own crawler; Jobify's
    robots.txt allows these pages), then read the full page of each new,
    relevant-looking job so the model sees company/location/requirements."""
    cfg = config.get("jobify_pages", {})
    if not config.get("sources", {}).get("jobify") or not cfg.get("urls"):
        return []
    try:
        resp = tavily.extract(urls=cfg["urls"], extract_depth="basic")
    except Exception as e:
        log(f"Jobify role pages: Tavily extract failed: {e}")
        return []

    found = {}
    for page in resp.get("results", []):
        content = page.get("raw_content") or ""
        n_before = len(found)
        for title, url in JOBIFY_JOB_URL.findall(content):
            found.setdefault(url if url.startswith("http") else "https://jobify360.co.il" + url, title.strip())
        for url, title in JOBIFY_JSONLD_ITEM.findall(content):
            found.setdefault(url, title.strip())
        log(f"Jobify page {page.get('url')}: {len(found) - n_before} jobs "
            f"(content {len(content)} chars)")
        if len(found) == n_before:
            log(f"  content sample: {content[:600]!r}")
    for f in resp.get("failed_results", []):
        log(f"Jobify page failed: {f}")

    candidates = [(u, t) for u, t in found.items()
                  if stable_id("jobify", u) not in seen_ids
                  and js.classify_job(t) is not None and not js.is_senior(t)]
    log(f"Jobify: {len(found)} jobs listed, {len(candidates)} new and relevant-looking")
    candidates = candidates[:JOBIFY_DETAIL_CAP]
    if not candidates:
        return []

    details = {}
    try:
        dresp = tavily.extract(urls=[u for u, _ in candidates], extract_depth="basic")
        details = {r.get("url"): r.get("raw_content") or "" for r in dresp.get("results", [])}
    except Exception as e:
        log(f"Jobify job pages: Tavily extract failed ({e}) - using titles only.")

    return [{"url": u, "title": t, "content": details.get(u, "")[:2500], "source_key": "jobify"}
            for u, t in candidates]


EXTRACTION_PROMPT = """\
Below is a JSON array of search results, each already confirmed to be an
individual job posting page (not a listing/search page) from a job board in
Israel. Extract structured data for EVERY item — do not filter by
seniority or role relevance, that is handled separately downstream. Only
skip an item if it's clearly not a job at all (e.g. a login wall, an error
page, a generic homepage with no job title visible).

For each item, output:
- "url": the exact url, copied verbatim from the input
- "company": best-guess company name from the title/snippet ("" if you
  really can't tell)
- "title": the job title, cleaned up (strip site-name suffixes like
  "| AllJobs" or "- LinkedIn")
- "location": city/area if mentioned, else ""
- "source": one short label (e.g. "LinkedIn", "AllJobs", "Greenhouse",
  "Lever", "Gotfriends", "Nisha", "Secret Tel Aviv")
- "description": one short sentence (in Hebrew) about the role/company
- "german": true only if the posting explicitly mentions German as a
  requirement or advantage (German speaker, Deutsch, דובר גרמנית), else false
- "physical_product": true if the company's core product is physical/
  tangible (hardware, energy, medtech, consumer goods) rather than deep
  cloud/dev-tools infrastructure; false if unclear
- "europe_customers": true if there's a signal of European clients/offices;
  false if unclear
- "stable_growth": true if there's a positive growth/funding signal; false
  if unclear

- "excluded_background": true if the job requires a professional background
  the candidate does not have: a legal background (law degree, lawyer,
  legal experience, רקע משפטי), a practical-engineer diploma (הנדסאי), a
  degree in engineering, an accounting background (CPA, ראיית חשבון), or a
  programming/coding background (writing code, software development),
  whether stated as required or mandatory (an "advantage only" is false),
  including when only listed in the title; false if unclear or merely a
  company in the legal field with no such requirement
- "in_israel": true only if the job itself is located in Israel (or is a
  remote role explicitly open to people in Israel). false if it is based
  abroad or targets residents of another country. A foreign target market
  (e.g. "US market") is fine when the job sits in Israel. For Greenhouse and
  Lever (global boards) require a sign of Israel. For LinkedIn and the Israeli
  sites (AllJobs, Secret Tel Aviv, Jobify) default to true when the location is
  not stated; use false only with a clear sign the job is abroad (a foreign
  city or country, "US-based", etc.).

Return a JSON object: {{"jobs": [...]}}. One entry per input item (unless
skipped per the rule above).

Items (JSON array):
{items}
"""


EXTRACT_BATCH_SIZE = 15


def pick_model(openai_client, config):
    """First model from config's openai_models.preferred that this OpenAI
    account can actually use - so upgrading is a config edit, and a model the
    account lacks never breaks the run."""
    preferred = config.get("openai_models", {}).get("preferred") or ["gpt-4o"]
    try:
        available = {m.id for m in openai_client.models.list()}
    except Exception as e:
        log(f"Could not list OpenAI models ({e}); using {preferred[-1]}.")
        return preferred[-1]
    for name in preferred:
        if name in available:
            return name
    log(f"None of {preferred} available; falling back to gpt-4o.")
    return "gpt-4o"


def extract_with_gpt(openai_client, hits, model):
    # Batches with a pause: one giant prompt previously blew OpenAI's
    # tokens-per-minute limit (429).
    jobs = []
    for i in range(0, len(hits), EXTRACT_BATCH_SIZE):
        if i:
            time.sleep(20 if model == "gpt-4o" else 5)
        jobs.extend(_extract_batch(openai_client, hits[i:i + EXTRACT_BATCH_SIZE], model))
    return jobs


def _call_model(openai_client, model, prompt):
    kwargs = dict(model=model, messages=[{"role": "user", "content": prompt}],
                  response_format={"type": "json_object"})
    if model.startswith(("gpt-5", "o1", "o3", "o4")):
        # Reasoning models: no temperature; token budget covers reasoning too.
        kwargs.update(max_completion_tokens=24000, reasoning_effort="low")
    else:
        kwargs.update(temperature=0.2, max_completion_tokens=8000)
    resp = openai_client.chat.completions.create(**kwargs)
    return resp.choices[0].message.content


def _extract_batch(openai_client, hits, model):
    if not hits:
        return []

    log(f"Sample of raw hits fed to {model}:")
    for h in hits[:8]:
        log(f"  {h['url']}  |  {h['title']}")

    items_json = json.dumps(
        [{"url": h["url"], "title": h["title"], "snippet": h["content"]} for h in hits],
        ensure_ascii=False,
    )
    prompt = EXTRACTION_PROMPT.format(items=items_json)

    raw = ""
    for attempt in (1, 2):
        try:
            raw = _call_model(openai_client, model, prompt)
            jobs = json.loads(raw).get("jobs", [])
            break
        except Exception as e:
            log(f"{model} batch failed (attempt {attempt}): {e}")
            jobs = []
            if attempt == 1:
                time.sleep(30)
    if not jobs:
        log(f"{model} returned 0 jobs. Raw response (first 1500 chars): {raw[:1500]}")

    # Say which items the model dropped, instead of losing them silently.
    returned = {j.get("url") for j in jobs}
    for h in hits:
        if h["url"] not in returned:
            log(f"  Model skipped (judged not a job): {h['url']}  |  {h['title']}")
    return jobs


# Verified 2026-07-21 against real listings the candidate flagged as closed:
# LinkedIn still returns 200 for a closed posting but marks it with this exact
# class name; AllJobs instead returns a plain HTTP 410 for closed postings.
# Other sites aren't verified yet, so only the universal status-code check
# applies to them for now - no unverified keyword guessing.
CLOSED_TEXT_SIGNALS = {
    "linkedin.com": ["closed-job__flavor--closed"],
}
CLOSED_STATUS_CODES = {404, 410}
LIVENESS_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)


def is_job_closed(url: str) -> bool:
    # Runs only on the final ~10-20 candidates per category, not the raw
    # search hits - a plain HTTP GET, no paid API involved. Fails open (keeps
    # the job) on network errors or unrecognized-site responses, since wrongly
    # dropping an open job is worse than occasionally missing a closed one.
    try:
        resp = requests.get(url, headers={"User-Agent": LIVENESS_USER_AGENT}, timeout=8)
    except requests.RequestException as e:
        log(f"Liveness check failed for {url}: {e} - keeping job.")
        return False

    if resp.status_code in CLOSED_STATUS_CODES:
        return True
    if resp.status_code >= 400:
        return False  # probably bot-blocked, not necessarily closed

    domain = urlparse(url).netloc
    html_lower = resp.text.lower()
    for site, signals in CLOSED_TEXT_SIGNALS.items():
        if site in domain:
            return any(s in html_lower for s in signals)
    return False


def filter_closed_jobs(jobs: list) -> tuple:
    open_jobs = []
    closed_ids = []
    for job in jobs:
        url = job.get("url", "")
        if url and is_job_closed(url):
            log(f"Dropping closed job: {job.get('title', '')} ({url})")
            closed_ids.append(job["id"])
            continue
        open_jobs.append(job)
    return open_jobs, closed_ids


def stable_id(source, url):
    h = hashlib.sha1(url.encode("utf-8")).hexdigest()[:16]
    return f"{(source or 'unknown').lower().replace(' ', '_')}_{h}"


def already_scanned_today() -> bool:
    """The workflow fires several times a day as retry attempts (GitHub's
    schedule trigger is unreliable - see .claude/skills/job-scraper.md). Once
    any attempt succeeds, later attempts the same day should no-op instead of
    re-searching and potentially double-reporting."""
    results = js.load_json(js.RESULTS_FILE)
    run_date = results.get("run_date", "")
    today = datetime.now(timezone.utc).date().isoformat()
    return run_date[:10] == today


PAUSE_UNTIL = "2026-12-01"  # scans are paused (no-op) before this UTC date; set "" to disable


def main():
    if PAUSE_UNTIL and datetime.now(timezone.utc).date().isoformat() < PAUSE_UNTIL:
        log(f"Scanning paused until {PAUSE_UNTIL} - skipping.")
        return

    if os.environ.get("FORCE_SCAN") != "1" and already_scanned_today():
        log("Already scanned successfully today - skipping this retry attempt.")
        return

    tavily_key = os.environ.get("TAVILY_API_KEY")
    openai_key = os.environ.get("OPENAI_API_KEY")
    if not tavily_key or not openai_key:
        log("Missing TAVILY_API_KEY or OPENAI_API_KEY in environment.")
        sys.exit(1)

    config = load_config()
    tavily = TavilyClient(api_key=tavily_key)
    openai_client = OpenAI(api_key=openai_key)

    queries = build_queries(config)
    log(f"Running {len(queries)} Tavily queries...")
    hits, failed_queries = search_jobs(tavily, queries)
    log(f"Found {len(hits)} raw search hits.")
    board_hits = fetch_company_boards(config)
    if queries and failed_queries == len(queries) and not board_hits:
        # Every source failed (e.g. Tavily usage limit hit). Fail loudly and do
        # NOT write today's run_date - otherwise the day looks "scanned" with 0
        # results and the later retry attempts skip instead of trying again.
        log("All Tavily queries and company boards failed - aborting without recording a scan.")
        sys.exit(1)
    jobify_hits = fetch_jobify(tavily, config, js.get_seen_ids())
    known_urls = {h["url"] for h in hits}
    for extra in (board_hits, jobify_hits):
        hits += [h for h in extra if h["url"] not in known_urls]
        known_urls |= {h["url"] for h in extra}
    structured_by_url = {h["url"]: h["structured"] for h in board_hits}
    model = pick_model(openai_client, config)
    log(f"Using OpenAI model: {model}")

    # Dedup against already-reported URLs BEFORE spending GPT tokens on them -
    # the dedup ID only depends on the URL (via source_for_url + hash), so
    # this check doesn't need to wait for extraction/classification.
    seen_ids = js.get_seen_ids()
    id_by_url = {}
    new_hits = []
    skipped_seen = 0
    for h in hits:
        job_id = stable_id(h["source_key"], h["url"])
        id_by_url[h["url"]] = job_id
        if job_id in seen_ids:
            skipped_seen += 1
            continue
        new_hits.append(h)
    log(f"Skipped {skipped_seen} already-seen URLs before extraction.")

    extracted = extract_with_gpt(openai_client, new_hits, model)
    log(f"{model} extracted {len(extracted)} of {len(new_hits)} new hits.")

    raw_jobs = []
    got_urls = set()
    for job in extracted:
        url = job.get("url", "")
        if not url or url not in id_by_url or url in got_urls:
            continue
        got_urls.add(url)
        job["id"] = id_by_url[url]
        # Company-board fields come from the employer's own system - trust
        # them over the model's reading; the job is in Israel by construction.
        if url in structured_by_url:
            job.update(structured_by_url[url])
            job["in_israel"] = True
        raw_jobs.append(job)
    # A company-board job the model skipped is still a real, relevant job.
    for h in new_hits:
        if h["url"] in structured_by_url and h["url"] not in got_urls:
            raw_jobs.append({**structured_by_url[h["url"]], "url": h["url"],
                             "id": id_by_url[h["url"]], "in_israel": True, "description": ""})

    results = js.process_jobs(raw_jobs, seen_ids)
    stats = results["stats"]
    log(f"Filter: checked {stats['checked']}, dropped {stats['drops']}")
    for reason, titles in stats["dropped_titles"].items():
        for t in titles:
            log(f"  dropped [{reason}]: {t}")

    results["cs"], cs_closed_ids = filter_closed_jobs(results["cs"])
    results["operations"], ops_closed_ids = filter_closed_jobs(results["operations"])
    closed_ids = cs_closed_ids + ops_closed_ids
    if closed_ids:
        log(f"Dropped {len(closed_ids)} closed jobs after liveness check.")

    js.update_seen(results, extra_ids=closed_ids)
    js.save_results(results)
    js.write_rejected(results)
    write_readme(results)

    total = len(results["cs"]) + len(results["operations"])
    log(f"Done. {total} new jobs ({len(results['cs'])} CS, {len(results['operations'])} Ops).")


REPORT_MARKER = "# דוח משרות יומי - "
MAX_README_DAYS = 14


def write_readme(results):
    header = [
        "# claude-code-jobs",
        "",
        "Daily job scanner for Customer Success and Account Executive/Manager roles in Israel.",
        "Runs via GitHub Actions: searches job sites via the Tavily Search API and reads",
        "the official job boards of the companies in `config.json` (Greenhouse/Lever/Ashby);",
        "an OpenAI model extracts and scores, job_scraper.py filters/deduplicates.",
        "",
        "- `seen_jobs.json` - IDs of jobs already reported (used for deduplication).",
        "- `latest_results.json` - results from the most recent scan.",
        "- `config.json` - search terms, filters, and the German-language preference.",
        "- Shortlisted jobs get a final liveness check; postings no longer accepting",
        "  applications are dropped before the report is written.",
        f"- Keeps the last {MAX_README_DAYS} days of reports below, so a missed day is still visible.",
        "",
    ]

    readme_path = js.BASE_DIR / "README.md"
    previous_reports = []
    if readme_path.exists():
        existing = readme_path.read_text(encoding="utf-8")
        idx = existing.find(REPORT_MARKER)
        if idx != -1:
            previous_reports = [
                REPORT_MARKER + chunk.strip()
                for chunk in existing[idx:].split(REPORT_MARKER)
                if chunk.strip()
            ]

    today_report = js.format_report(results)
    all_reports = ([today_report] + previous_reports)[:MAX_README_DAYS]

    with open(readme_path, "w", encoding="utf-8") as f:
        f.write("\n".join(header) + "\n" + "\n\n".join(all_reports) + "\n")


if __name__ == "__main__":
    main()
