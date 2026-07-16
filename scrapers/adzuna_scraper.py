# scrapers/adzuna_scraper.py
import time
import logging
import requests
from datetime import datetime, timezone

from config import (
    ADZUNA_BASE_URL,
    ADZUNA_COUNTRY,
    ADZUNA_APP_ID,
    ADZUNA_APP_KEY,
    SEARCH_KEYWORD,
    RESULTS_PER_PAGE,
    MAX_PAGES,
    REQUEST_DELAY,
    REQUEST_TIMEOUT,
)

logger = logging.getLogger(__name__)

def fetch_page(page: int) -> dict | None:
    """
    Fetch a single page from Adzuna API.
    API reference: https://developer.adzuna.com/docs/search
    """
    url = f"{ADZUNA_BASE_URL}/{ADZUNA_COUNTRY}/search/{page}"
    params = {
        "app_id": ADZUNA_APP_ID,
        "app_key": ADZUNA_APP_KEY,
        "results_per_page": RESULTS_PER_PAGE,
        "what": SEARCH_KEYWORD,
        "content-type": "application/json"
    }

    try:
        logger.info(f"Fetching Adzuna API page {page}...")
        response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        logger.error(f"API request failed on page {page}: {e}")
    except ValueError:
        logger.error(f"Failed to parse JSON response on page {page}")
    
    return None

def standardize_job(api_job: dict, scrape_timestamp: str, page: int) -> dict:
    """
    Convert Adzuna API format to our standard DE pipeline schema.
    """
    return {
        "title": api_job.get("title", ""),
        "company": api_job.get("company", {}).get("display_name", ""),
        "location": ", ".join(api_job.get("location", {}).get("area", [])),
        "experience": "N/A",  # Adzuna doesn't easily expose this in standard tier
        "salary": f"{api_job.get('salary_min', '')} - {api_job.get('salary_max', '')}".strip(" -") or "Not disclosed",
        "description": api_job.get("description", ""),
        "tags": [api_job.get("category", {}).get("label", "")],
        "job_url": api_job.get("redirect_url", ""),
        "source": "adzuna.com",
        "scraped_at": scrape_timestamp,
        "page_number": page,
    }

def scrape_jobs(max_pages: int = MAX_PAGES) -> list[dict]:
    """
    Main scraping function using Adzuna API.
    Orchestrates pagination and returns collected job records.
    """
    if ADZUNA_APP_ID == "YOUR_APP_ID_HERE" or ADZUNA_APP_KEY == "YOUR_APP_KEY_HERE":
        logger.warning("Adzuna API credentials not configured! Please set ADZUNA_APP_ID and ADZUNA_APP_KEY in config.py")
        return []

    all_jobs = []
    scrape_timestamp = datetime.now(timezone.utc).isoformat()

    for page in range(1, max_pages + 1):
        data = fetch_page(page)

        if not data or not data.get("results"):
            logger.warning(f"No results returned for page {page}, stopping pagination")
            break

        if page == 1:
            total = data.get("count", 0)
            logger.info(f"Adzuna reports ~{total:,} total results for this search")

        api_results = data.get("results", [])
        
        for app_result in api_results:
            job = standardize_job(app_result, scrape_timestamp, page)
            all_jobs.append(job)

        logger.info(f"Page {page}: collected {len(api_results)} jobs (total so far: {len(all_jobs)})")

        if page < max_pages:
            time.sleep(REQUEST_DELAY)

    logger.info(f"API extraction complete. Total jobs collected: {len(all_jobs)}")
    return all_jobs
