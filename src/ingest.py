import logging
from pathlib import Path
import duckdb
import requests

from src.config import (
    BASE_PARQUET_URL,
    ZONE_LOOKUP_URL,
    DATA_RAW_DIR,
    DATA_PROCESSED_DIR,
    DB_PATH,
    SQL_DIR,
    YEAR,
    MONTHS,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger(__name__)


def download_file(url: str, dest: Path, chunk_size: int = 8192) -> None:
    """
    Stream-download a file to disk if it doesn't already exist.
    """
    if dest.exists() and dest.stat().st_size > 0:
        logger.info("Skipping download (already exists): %s", dest.name)
        return

    logger.info("Downloading %s -> %s", url, dest.name)
    temp_dest = dest.with_suffix(dest.suffix + ".part")

    try:
        with requests.get(url, stream = True, timeout = 60) as response:
            response.raise_for_status()
            with open(temp_dest, "wb") as f:
                for chunk in response.iter_content(chunk_size = chunk_size):
                    if chunk:
                        f.write(chunk)
        # Rename so interrupted downloads never leave corrupt files
        temp_dest.rename(dest)
        size_mb = dest.stat().st_size / (1024 * 1024)
        logger.info("Downloaded %s (%.2f MB)", dest.name, size_mb)
    except Exception:
        if temp_dest.exists():
            temp_dest.unlink()
        raise


def fetch_raw_data() -> None:
    """
    Download NYC TLC yellow taxi parquet files and zone lookup CSV.
    """
    DATA_RAW_DIR.mkdir(parents = True, exist_ok = True)

    # Zone lookup dimension table
    zone_dest = DATA_RAW_DIR / "taxi_zone_lookup.csv"
    download_file(ZONE_LOOKUP_URL, zone_dest)

    # Monthly trip fact tables
    for month in MONTHS:
        filename = f"yellow_tripdata_{YEAR}-{month:02d}.parquet"
        url = f"{BASE_PARQUET_URL}/{filename}"
        dest = DATA_RAW_DIR / filename
        download_file(url, dest)


def load_into_duckdb() -> None:
    """
    Execute SQL ingestion script to register raw tables in DuckDB.
    """
    DATA_PROCESSED_DIR.mkdir(parents = True, exist_ok = True)
    sql_file = SQL_DIR / "01_ingest_schema.sql"
    sql_query = sql_file.read_text(encoding="utf-8")

    # Inject absolute paths safely for DuckDB
    parquet_glob = str(DATA_RAW_DIR / "yellow_tripdata_*.parquet")
    zone_csv = str(DATA_RAW_DIR / "taxi_zone_lookup.csv")
    sql_query = sql_query.replace(
        "{{PARQUET_GLOB}}", parquet_glob
    ).replace("{{ZONE_CSV}}", zone_csv)

    logger.info("Connecting to DuckDB at %s", DB_PATH)
    with duckdb.connect(str(DB_PATH)) as con:
        con.execute(sql_query)

        # Quick row count verification
        trip_count = con.execute("SELECT COUNT(*) FROM raw_trips").fetchone()[0]
        zone_count = con.execute("SELECT COUNT(*) FROM dim_zones").fetchone()[0]
        logger.info("Loaded raw_trips: %s rows", f"{trip_count:,}")
        logger.info("Loaded dim_zones: %s rows", f"{zone_count:,}")


def main() -> None:
    fetch_raw_data()
    load_into_duckdb()


if __name__ == "__main__":
    main()
