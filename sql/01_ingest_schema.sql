-- Purpose: Ingest raw NYC TLC zone lookup CSV and Yellow Taxi Parquet files into DuckDB

-- 1. Dimension table: taxi zone lookup
CREATE OR REPLACE TABLE dim_zones AS
SELECT
    CAST(LocationID as INTEGER) AS location_id,
    TRIM(Borough) AS borough,
    TRIM(Zone) AS zone,
    TRIM(service_zone) AS service_zone
FROM read_csv_auto('{{ZONE_CSV}}', header = true);

-- 2. Fact table: Raw Yellow Taxi Trips (union_by_name handles minor column-order diffs)
CREATE OR REPLACE TABLE raw_trips AS
SELECT
    CAST(VendorID AS INTEGER) AS vendor_id,
    CAST(tpep_pickup_datetime AS TIMESTAMP) AS pickup_datetime,
    CAST(tpep_dropoff_datetime AS TIMESTAMP) AS dropoff_datetime,
    CAST(passenger_count AS DOUBLE) AS passenger_count,
    CAST(trip_distance AS DOUBLE) AS trip_distance,
    CAST(PULocationID AS INTEGER) AS pu_location_id,
    CAST(DOLocationID AS INTEGER) AS do_location_id,
    CAST(payment_type AS INTEGER) AS payment_type,
    CAST(fare_amount AS DOUBLE) AS fare_amount,
    CAST(tip_amount AS DOUBLE) AS tip_amount,
    CAST(total_amount AS DOUBLE) AS total_amount
FROM read_parquet('{{PARQUET_GLOB}}', union_by_name = true);
