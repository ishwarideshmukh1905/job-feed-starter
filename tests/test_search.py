
from jobfeed.feed import search


SAMPLE_JOBS = [
    {
        "id": "1",
        "title": "Data Analyst",
        "company": "ABC",
        "city": "Pune",
        "experience": "Fresher",
        "posted_on": "2026-11-20"
    },
    {
        "id": "2",
        "title": "Backend Engineer",
        "company": "XYZ",
        "city": "Mumbai",
        "experience": "0-2 years",
        "posted_on": "2026-11-25"
    },
    {
        "id": "3",
        "title": "Senior Analyst",
        "company": "PQR",
        "city": "Pune",
        "experience": "3-5 years",
        "posted_on": "2026-11-28"
    }
]


def test_search_by_city():
    results = search(SAMPLE_JOBS, city="pune")
    assert all(job["city"] == "Pune" for job in results)


def test_search_by_role():
    results = search(SAMPLE_JOBS, role_contains="analyst")
    assert all("analyst" in job["title"].lower() for job in results)


def test_search_fresher_only():
    results = search(SAMPLE_JOBS, fresher_only=True)
    assert all(job["experience"] != "3-5 years" for job in results)


def test_search_without_fresher_filter():
    results = search(SAMPLE_JOBS, fresher_only=False)
    assert len(results) == 3


def test_search_sorted_newest_first():
    results = search(SAMPLE_JOBS, fresher_only=False)
    dates = [job["posted_on"] for job in results]
    assert dates == sorted(dates, reverse=True)


def test_search_city_and_role_together():
    results = search(
        SAMPLE_JOBS,
        city="Pune",
        role_contains="analyst"
    )
    assert len(results) == 1
    assert results[0]["id"] == "1"
