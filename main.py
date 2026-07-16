# main.py
# The entry point. Wires everything together but does almost no logic itself.
#
# DE principle: Orchestration vs. execution. main.py orchestrates —
# it calls the right modules in the right order. The actual work happens
# in the modules. At Level 2, Airflow will replace this file as the orchestrator,
# and each module becomes a Task in a DAG. Writing it this way now means
# almost zero refactoring when that time comes.

import logging
import sys

from config import RAW_DATA_DIR, OUTPUT_FORMAT, MAX_PAGES
from scrapers.adzuna_scraper import scrape_jobs
from utils.io_utils import save_jobs


def setup_logging():
    """
    Configure logging for the whole application.
    Using the root logger means all modules (scraper, parser, io_utils)
    automatically send their logs here — no config needed in each file.

    At Level 2+, you'd write logs to a file or a log aggregator (e.g., Loki).
    For now, stdout is fine.
    """
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[logging.StreamHandler(sys.stdout)],
    )


def run_pipeline():
    """
    The pipeline function. Even at Level 1, naming this 'pipeline'
    is intentional — it's the same concept you'll use in Airflow DAGs.

    Level 1 pipeline: Extract → Save
    Level 2 pipeline: Extract → Validate → Load → Deduplicate
    Level 3 pipeline: Extract → Load → dbt Transform → Serve
    """
    logger = logging.getLogger(__name__)
    logger.info("=" * 50)
    logger.info("DE Pulse — Level 1 Pipeline Starting")
    logger.info(f"Config: max_pages={MAX_PAGES}, output_format={OUTPUT_FORMAT}")
    logger.info("=" * 50)

    # Step 1: Extract
    logger.info("STEP 1: Gathering jobs from Adzuna API...")
    jobs = scrape_jobs(max_pages=MAX_PAGES)

    if not jobs:
        logger.error("No jobs collected. Check your internet connection or Adzuna's response.")
        sys.exit(1)

    # Step 2: Load (to local files for now)
    logger.info(f"STEP 2: Saving {len(jobs)} jobs as {OUTPUT_FORMAT.upper()}...")
    output_path = save_jobs(jobs, RAW_DATA_DIR, format=OUTPUT_FORMAT)

    if output_path:
        logger.info("=" * 50)
        logger.info(f"Pipeline complete. Output: {output_path}")
        logger.info("=" * 50)
    else:
        logger.error("Pipeline failed at save step.")
        sys.exit(1)


if __name__ == "__main__":
    setup_logging()
    run_pipeline()
