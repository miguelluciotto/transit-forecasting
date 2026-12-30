from pathlib import Path

# Base paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
SQL_DIR = PROJECT_ROOT / "sql"
ARTIFACTS_DIR = PROJECT_ROOT / "artifacts"

# Database file
DB_PATH = DATA_PROCESSED_DIR / "transit.duckdb"

# NYC TLC dataset window (6 months for fast iteration)
YEAR = 2024
MONTHS = [1, 2, 3, 4, 5, 6]

# Base URLs for official NYC TLC public cloud distribution
BASE_PARQUET_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data"
ZONE_LOOKUP_URL = "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv"

# Modeling scope
TOP_N_ZONES = 50
RANDOM_SEED = 42
