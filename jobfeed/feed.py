
"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter."""

import json
import re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai"
}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.casefold(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()

    if "fresher" in e or "intern" in e:
        return 0

    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1


def _canonical_url(url):
    """Remove common tracking parameters from a job URL."""
    if not url:
        return ""

    parts = urlsplit(url.strip())

    tracking_params = {
        "fbclid", "gclid", "mc_cid", "mc_eid"
    }

    query = [
        (key, value)
        for key, value in parse_qsl(parts.query, keep_blank_values=True)
        if not key.casefold().startswith("utm_")
        and key.casefold() not in tracking_params
    ]

    return urlunsplit((
        parts.scheme.casefold(),
        parts.netloc.casefold(),
        parts.path.rstrip("/"),
        urlencode(query),
        ""
    ))


def dedupe(jobs):
    """Remove duplicate posts, ignoring case and URL tracking parameters."""
    seen, seen_urls, out = set(), set(), []

    for j in jobs:
        key = (
            str(j.get("company", "")).strip().casefold(),
            str(j.get("title", "")).strip().casefold(),
            normalize_city(str(j.get("city", ""))).casefold()
        )

        url = _canonical_url(j.get("url"))

        if key in seen or (url and url in seen_urls):
            continue

        seen.add(key)

        if url:
            seen_urls.add(url)

        out.append(j)

    return out


def fresher_feed(jobs):
    return [
        dict(j, city=normalize_city(j["city"]))
        for j in dedupe(jobs)
        if is_fresher(j)
    ]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """
    Search jobs by city and role.

    By default, returns only fresher-friendly jobs.
    Results are sorted by posting date, newest first.
    """
    results = []

    normalized_city = normalize_city(city).casefold() if city else None

    for job in dedupe(jobs):

        # Normalize the job city
        job_city = normalize_city(str(job.get("city", "")))

        # Filter by city
        if normalized_city and job_city.casefold() != normalized_city:
            continue

        # Filter by role/title
        if role_contains:
            role = str(job.get("title", ""))
            if role_contains.casefold() not in role.casefold():
                continue

        # Filter fresher-friendly jobs
        if fresher_only and not is_fresher(job):
            continue

        results.append(dict(job, city=job_city))

    # Newest jobs first
    results.sort(
        key=lambda job: job.get("posted_on", ""),
        reverse=True
    )

    return results

