#!/usr/bin/env python3
"""
Helper module for job scraper logic: filtering, deduplication, classification, formatting.
Actual web fetching is done by the Claude agent using WebSearch/WebFetch tools.
"""

import json
import re
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).parent
SEEN_JOBS_FILE = BASE_DIR / "seen_jobs.json"
CONFIG_FILE = BASE_DIR / "config.json"
RESULTS_FILE = BASE_DIR / "latest_results.json"

MAX_SEEN_IDS = 5000


def load_json(path: Path):
    if path.exists():
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_json(path: Path, data) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def make_job_id(source: str, title: str, company: str) -> str:
    t = re.sub(r'[^a-z0-9]', '_', title.lower()[:40])
    c = re.sub(r'[^a-z0-9]', '_', company.lower()[:20])
    return f"{source}_{t}_{c}"


EXCLUDE_BACKGROUND_TITLE = ["legal", "lawyer", "משפט", "עורך דין", "עו\"ד", "הנדסאי",
                            "מהנדס", "accountant", "cpa ", "רואה חשבון", "ראיית חשבון", "רו\"ח",
                            "software developer", "programmer", "מתכנת"]

# Defaults; config.json's "filters" section is the source of truth when present
# (it used to hold its own copy that the code silently ignored).
_DEFAULT_EXCLUDE_SENIORITY = [
    "senior", "sr.", "sr", "lead", "head of", "director", "vp", "vice president",
    "principal", "staff", "chief", "בכיר", "מנהל בכיר", "team lead", "manager of managers",
]

# Places that prove a job is in Israel (also the location allow-list).
_DEFAULT_ISRAEL_PLACES = [
    "israel", "ישראל",
    "תל אביב", "גוש דן", "מרכז", "רמת גן", "פתח תקווה", "פתח תקוה", "הרצליה", "רעננה",
    "נתניה", "ראשון לציון", "בני ברק", "גבעתיים", "חולון", "בת ים", "אור יהודה",
    "כפר סבא", "הוד השרון", "ראש העין", "קריית אונו", "יהוד", "שוהם", "לוד", "רחובות",
    "נס ציונה", "מודיעין", "איירפורט סיטי", "קיסריה", "ירושלים", "באר שבע",
    "חיפה", "יקנעם", "קריית ביאליק", "קריות", "מגדל העמק", "נצרת",
    "tel aviv", "herzliya", "herzelia", "raanana", "ra'anana", "haifa", "yokneam", "yoqneam",
    "petah tikva", "petah tiqva", "petach tikva", "rishon", "netanya", "ramat gan",
    "givatayim", "bnei brak", "holon", "bat yam", "or yehuda", "kfar saba", "hod hasharon",
    "rosh haayin", "rosh ha'ayin", "kiryat ono", "yehud", "airport city", "lod", "rehovot",
    "ness ziona", "nes ziona", "modiin", "modi'in", "caesarea", "jerusalem", "beer sheva",
    "be'er sheva", "migdal haemek", "nazareth",
]

# Location values that are fine without naming a place in Israel.
_GENERIC_OK_LOCATIONS = ["remote", "hybrid", "center", "central"]

_config = {}
try:
    with open(Path(__file__).parent / "config.json", encoding="utf-8") as _f:
        _config = json.load(_f).get("filters", {})
except (OSError, ValueError):
    pass

EXCLUDE_SENIORITY = _config.get("exclude_seniority") or _DEFAULT_EXCLUDE_SENIORITY
ISRAEL_PLACES = _config.get("include_locations") or _DEFAULT_ISRAEL_PLACES
TARGET_COUNT = int(_config.get("target_count_per_type") or 10)

CS_TERMS = [
    "customer success", "csm", "customer success manager", "customer success specialist",
    "client success", "הצלחת לקוחות", "מנהל הצלחת לקוחות",
    "customer experience", "cx manager", "client manager", "customer advocate",
    # Added 2026-12-06: same job family, different names.
    "onboarding", "implementation manager", "implementation specialist",
    "implementation consultant", "client services", "customer engagement",
    "renewals manager", "customer adoption", "adoption manager", "אונבורדינג", "מנהל הטמעה",
]

# Repurposed 2026-07-13: was Operations (operations manager, RevOps, etc.) - the
# candidate asked to stop searching Operations roles and search Account
# Executive/Account Manager roles instead. Kept the "operations" key name
# throughout the code/JSON schema to avoid touching every reference; only the
# search terms and the human-facing report heading changed.
OPS_TERMS = [
    "account executive", "account manager", "sales account manager",
    "key account manager", "strategic account manager", "account management",
    "מנהל לקוחות", "מנהל תיקי לקוחות", "מנהל קשרי לקוחות", "אקאונט",
    "partner manager", "channel manager", "client partner",
    # Added 2026-11-02: Pre-Sales roles share this second bucket.
    "pre-sales", "presales", "pre sales", "presale", "solutions engineer", "solution engineer",
    "solution consultant", "solutions consultant", "פרה סייל", "פרי סייל", "פריסייל", "פרה-סייל",
]

# Hebrew job titles use gendered slash forms ("מנהל/ת", "מנהלת") that break
# plain substring matching - fold them to the base form first.
_HEBREW_GENDER = [(re.compile(r"\s*/\s*(ת|ית|ה|יות)(?=[\s,)\-–]|$)"), ""),
                  (re.compile(r"\((ת|ית|ה)\)"), ""),
                  (re.compile(r"מנהלת"), "מנהל")]


def normalize_title(title: str) -> str:
    t = (title or "").lower()
    for pat, rep in _HEBREW_GENDER:
        t = pat.sub(rep, t)
    return re.sub(r"\s+", " ", t)


def _has_term(text: str, term: str) -> bool:
    term = term.lower()
    if re.fullmatch(r"[a-z .'-]+", term):
        # English terms need word boundaries: "lead" must not match "leading",
        # "staff" not "staffing", "sr" not "isr".
        return re.search(r"(?<![a-z])" + re.escape(term.strip()) + r"(?![a-z])", text) is not None
    return term in text


def is_senior(title: str) -> bool:
    t = normalize_title(title)
    return any(_has_term(t, s) for s in EXCLUDE_SENIORITY)


def _norm_location(location: str) -> str:
    return re.sub(r"[-–_,]+", " ", (location or "").lower())


def has_israel_signal(location: str) -> bool:
    loc = _norm_location(location)
    return any(p.lower().replace("-", " ") in loc for p in ISRAEL_PLACES)


def is_valid_location(location: str) -> bool:
    if not location or location.strip() == "":
        return True  # no location specified = include (might be remote)
    loc = _norm_location(location)
    return has_israel_signal(location) or any(g in loc for g in _GENERIC_OK_LOCATIONS)


GERMAN_TERMS = [
    "german speaker", "german language", "deutsch", "deutschkenntnisse",
    "דובר גרמנית", "דוברי גרמנית", "speaks german", "german proficiency",
]


def score_job(job: dict) -> int:
    """Returns a priority score. Higher = show first."""
    score = 0
    text = (job.get("title", "") + " " + job.get("description", "") + " " + job.get("notes", "")).lower()
    # GPT's own "german" flag counts too (it reads the full posting, the
    # keyword check only sees the one-line summary).
    if job.get("german") or any(t in text for t in GERMAN_TERMS):
        score += 2
        job["german"] = True
    if job.get("physical_product") or job.get("europe_customers"):
        score += 1
    if job.get("stable_growth"):
        score += 1
    return score


def classify_job(title: str) -> str | None:
    t = normalize_title(title)
    cs_score = sum(1 for term in CS_TERMS if term.lower() in t)
    ops_score = sum(1 for term in OPS_TERMS if term.lower() in t)
    if cs_score > 0 and cs_score >= ops_score:
        return "cs"
    if ops_score > 0:
        return "operations"
    return None


DROP_REASON_LABELS = {
    "duplicate": "כפילות",
    "senior": "בכירות",
    "background": "דרישת רקע (משפטי/הנדסה/חשבונאות/תכנות)",
    "abroad": "מחוץ לישראל",
    "location": "מיקום",
    "not_relevant": "תפקיד לא רלוונטי",
}


def process_jobs(raw_jobs: list[dict], seen_ids: set) -> dict:
    """Filter, classify, and deduplicate raw job list. Also counts why each
    dropped job was dropped (results["stats"]), so an empty report can be
    explained instead of guessed at."""
    cs_jobs = []
    ops_jobs = []
    title_company_seen = set()
    drops = {k: 0 for k in DROP_REASON_LABELS}
    dropped_titles = {k: [] for k in DROP_REASON_LABELS}

    dropped_jobs = []

    def drop(reason, job):
        drops[reason] += 1
        dropped_titles[reason].append(f"{job.get('title', '')} @ {job.get('company', '')} "
                                      f"[{job.get('location', '')}] {job.get('url', '')}")
        dropped_jobs.append({"reason": reason, **{k: job.get(k, "") for k in
                             ("title", "company", "location", "source", "url")}})

    for job in raw_jobs:
        job_id = job.get("id") or make_job_id(
            job.get("source", "unknown"), job.get("title", ""), job.get("company", "")
        )
        job["id"] = job_id

        if job_id in seen_ids:
            continue

        title = job.get("title", "")
        company = job.get("company", "")
        location = job.get("location", "")

        key = f"{title.lower().strip()}|{company.lower().strip()}"
        if key in title_company_seen:
            drop("duplicate", job)
            continue
        title_company_seen.add(key)

        if is_senior(title):
            drop("senior", job)
            continue
        # Requirements the candidate does not meet (legal, engineering, accounting,
        # programming): GPT flag, plus a keyword check on the title as a backstop.
        if job.get("excluded_background") or any(t in title.lower() for t in EXCLUDE_BACKGROUND_TITLE):
            drop("background", job)
            continue
        if job.get("in_israel") is False:  # candidate wants Israel-based jobs only
            drop("abroad", job)
            continue
        if not is_valid_location(location):
            drop("location", job)
            continue

        job_type = classify_job(title)
        if job_type == "cs":
            cs_jobs.append(job)
        elif job_type == "operations":
            ops_jobs.append(job)
        else:
            drop("not_relevant", job)

    # Score and sort: German-preferred jobs first
    for job in cs_jobs:
        job["score"] = score_job(job)
    for job in ops_jobs:
        job["score"] = score_job(job)

    cs_jobs.sort(key=lambda j: j.get("score", 0), reverse=True)
    ops_jobs.sort(key=lambda j: j.get("score", 0), reverse=True)

    return {
        "cs": cs_jobs[:TARGET_COUNT],
        "operations": ops_jobs[:TARGET_COUNT],
        "stats": {
            "checked": len(raw_jobs),
            "drops": drops,
            "dropped_titles": dropped_titles,
            "dropped_jobs": dropped_jobs,
            "extra_matches": max(0, len(cs_jobs) - TARGET_COUNT) + max(0, len(ops_jobs) - TARGET_COUNT),
        },
    }


def update_seen(results: dict[str, list[dict]], extra_ids: list[str] | None = None) -> None:
    # extra_ids lets callers mark jobs as seen without them being in the
    # reported results - e.g. a job dropped for being closed shouldn't be
    # re-fetched and re-checked every day just because it was never "seen".
    seen_data = load_json(SEEN_JOBS_FILE)
    seen_ids = list(seen_data.get("seen_ids", []))
    new_ids = [j["id"] for j in results["cs"] + results["operations"]] + list(extra_ids or [])
    all_ids = seen_ids + new_ids
    if len(all_ids) > MAX_SEEN_IDS:
        all_ids = all_ids[-MAX_SEEN_IDS:]
    seen_data["seen_ids"] = all_ids
    seen_data["last_run"] = datetime.now().isoformat()
    save_json(SEEN_JOBS_FILE, seen_data)


def save_results(results: dict[str, list[dict]]) -> None:
    save_json(RESULTS_FILE, {
        "run_date": datetime.now().isoformat(),
        "cs": results["cs"],
        "operations": results["operations"],
    })


def _format_job_line(i: int, job: dict) -> list[str]:
    url = job.get("url", "")
    # company can come back as "" (GPT couldn't tell) rather than missing -
    # `.get("company", "?")` doesn't catch that, so it must be checked
    # explicitly. The link wraps the title (always present) rather than the
    # company, so the link stays visible/clickable even when company is
    # unknown - a blank "**[]​(url)**" renders with no visible link text at all.
    company = job.get("company") or "חברה לא ידועה"
    title = job.get("title", "")
    location = job.get("location", "")
    source = job.get("source", "")
    flag = "🇩🇪 " if job.get("german") else ""
    if url:
        lines = [f"{i}. {flag}**{company}** – [{title}]({url})"]
    else:
        lines = [f"{i}. {flag}**{company}** – {title}"]
    meta = " | ".join(filter(None, [location, source]))
    if meta:
        lines.append(f"   _{meta}_")
    lines.append("")
    return lines


def format_report(results: dict[str, list[dict]]) -> str:
    run_date = datetime.now().strftime("%d/%m/%Y")
    lines = [
        f"# דוח משרות יומי - {run_date}",
        "",
        f"## Customer Success ({len(results['cs'])} משרות)",
        "",
    ]
    for i, job in enumerate(results["cs"], 1):
        lines += _format_job_line(i, job)

    lines += [f"## Account Executive / Account Manager / Pre-Sales ({len(results['operations'])} משרות)", ""]
    for i, job in enumerate(results["operations"], 1):
        lines += _format_job_line(i, job)

    total = len(results["cs"]) + len(results["operations"])
    german_count = sum(1 for j in results["cs"] + results["operations"] if j.get("german"))
    lines.append(f"---")
    german_note = f" | {german_count} עם יתרון גרמנית 🇩🇪" if german_count else ""
    lines.append(f'סה"כ: {total} משרות חדשות{german_note}')

    stats = results.get("stats")
    if stats:
        parts = [f"{n} {DROP_REASON_LABELS[k]}" for k, n in stats["drops"].items() if n]
        lines.append("")
        lines.append(f"_נבדקו {stats['checked']} משרות חדשות"
                     + (f". נפסלו: {', '.join(parts)}" if parts else "") + "._")
        if parts:
            lines.append("_[לרשימת המשרות שנפסלו, עם קישורים](rejected_jobs.md)_")
        if stats.get("extra_matches"):
            lines.append(f"_עוד {stats['extra_matches']} משרות מתאימות יופיעו בימים הבאים._")
    return "\n".join(lines)


REJECTED_FILE = BASE_DIR / "rejected_jobs.md"


def write_rejected(results: dict) -> None:
    """Every job dropped in this run, with links, grouped by reason - so the
    candidate can check for himself whether the filters are too strict.
    Overwritten each run (today only)."""
    stats = results.get("stats") or {}
    jobs = stats.get("dropped_jobs", [])
    lines = [f"# משרות שנפסלו - {datetime.now().strftime('%d/%m/%Y')}", "",
             f"נבדקו {stats.get('checked', 0)} משרות חדשות, נפסלו {len(jobs)}.",
             "הקובץ מתעדכן בכל סריקה ומציג רק את הסריקה האחרונה.", ""]
    for reason, label in DROP_REASON_LABELS.items():
        group = [j for j in jobs if j["reason"] == reason]
        if not group:
            continue
        lines += [f"## {label} ({len(group)})", ""]
        for i, j in enumerate(group, 1):
            company = j["company"] or "חברה לא ידועה"
            title = j["title"] or "(ללא כותרת)"
            link = f"[{title}]({j['url']})" if j["url"] else title
            meta = " | ".join(filter(None, [j["location"], j["source"]]))
            lines.append(f"{i}. **{company}** – {link}" + (f"  \n   _{meta}_" if meta else ""))
        lines.append("")
    REJECTED_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")


def get_seen_ids() -> set:
    seen_data = load_json(SEEN_JOBS_FILE)
    return set(seen_data.get("seen_ids", []))
