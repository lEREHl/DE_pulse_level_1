import os

# --- Adzuna API Credentials ---
# In production, these should be securely injected (e.g. from environment variables)
ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID", "86a00766")
ADZUNA_APP_KEY = os.getenv("ADZUNA_APP_KEY", "d73179b94e52d467f961c2ef6f83c4ae")

# --- API Settings ---
ADZUNA_BASE_URL = "https://api.adzuna.com/v1/api/jobs"
ADZUNA_COUNTRY = "in"           # Options: in, us, gb, au, ca, de ...
SEARCH_KEYWORD = "data engineer"
RESULTS_PER_PAGE = 50           # Adzuna's maximum results per page is 50
MAX_PAGES = 3                   # 3 pages * 50 results = 150 jobs

# Rate limiting
REQUEST_DELAY = 1.0             # Adzuna API rate limits usually allow ~1 request/sec
REQUEST_TIMEOUT = 15

# --- Output Settings ---
RAW_DATA_DIR = os.path.join(os.path.dirname(__file__), "raw_data")
OUTPUT_FORMAT = "json"          # Options: "json" or "csv"
