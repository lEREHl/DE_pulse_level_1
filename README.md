# DE Pulse - Level 1

This is the Level 1 module of the **DE Pulse** project. It serves as a foundational data engineering pipeline locally.

## Overview

The pipeline currently follows a simple **Extract → Load** structure:
1. **Extract**: Gathers jobs from the Adzuna API (`scrapers/adzuna_scraper.py`).
2. **Load**: Saves the extracted job data to local storage (`raw_data/`) in the specified format (configured via `config.py`).

The orchestration logic is cleanly decoupled in `main.py`. This separation ensures that the pipeline is ready for future integration with workflow orchestrators like Airflow, treating `main.py` simply as the orchestrator and the underlying modules as individual tasks.

## Setup Instructions

1. **Navigate to the root directory**:
   ```bash
   cd level_1
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv .venv
   # Activate on Windows:
   .venv\Scripts\activate
   # Activate on macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configuration**:
   Adjust the scraping settings in `config.py` (e.g., `MAX_PAGES`, `OUTPUT_FORMAT`) as necessary before running the pipeline.

## Running the Pipeline

To execute the pipeline, simply run the entry point file:
```bash
python main.py
```

Progress logs will be printed to the console, and the resulting extracted output will be saved automatically to the `raw_data/` directory.
