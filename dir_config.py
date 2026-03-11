from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

WEB_DIR = BASE_DIR / "web"
INDEX_FILE = WEB_DIR / "index.html"
UPDATE_CHECK_FILE = WEB_DIR / "version.html"

LIBRARY_DIR = BASE_DIR / "lib"
DATA_DIR = LIBRARY_DIR / "data"
UPDATES_DATA_FILE = DATA_DIR / "updates-data.json"
