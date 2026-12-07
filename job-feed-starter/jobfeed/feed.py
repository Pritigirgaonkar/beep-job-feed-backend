"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    """Normalize city names and known aliases without depending on casing."""
    if city is None:
        return ""
    cleaned = " ".join(str(city).strip().split())
    if not cleaned:
        return ""
    return CITY_ALIASES.get(cleaned.casefold(), cleaned.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not experience:
        return None
    e = str(experience).casefold()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+(?:\.\d+)?", e)
    if not nums:
        return None
    years = float(nums[0])
    return int(years) if years.is_integer() else years


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience", ""))
    return y is not None and y <= 1


def _dedupe_value(value):
    return " ".join(str(value or "").split()).casefold()


def dedupe(jobs):
    """Remove repeated posts by company, title and city, ignoring casing."""
    seen, out = set(), []
    for job in jobs:
        key = (
            _dedupe_value(job.get("company")),
            _dedupe_value(job.get("title")),
            normalize_city(job.get("city")).casefold(),
        )
        if key not in seen:
            seen.add(key)
            out.append(job)
    return out


def fresher_feed(jobs):
    """Return unique fresher posts with normalized city names."""
    return [
        dict(job, city=normalize_city(job.get("city", "")))
        for job in dedupe(jobs)
        if is_fresher(job)
    ]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and role text, newest posts first."""
    results = fresher_feed(jobs) if fresher_only else [
        dict(job, city=normalize_city(job.get("city", "")))
        for job in dedupe(jobs)
    ]

    if city and str(city).strip():
        wanted_city = normalize_city(city).casefold()
        results = [job for job in results if normalize_city(job.get("city", "")).casefold() == wanted_city]

    if role_contains and str(role_contains).strip():
        needle = str(role_contains).strip().casefold()
        results = [job for job in results if needle in str(job.get("title", "")).casefold()]

    return sorted(results, key=lambda job: str(job.get("posted_on", "")), reverse=True)
