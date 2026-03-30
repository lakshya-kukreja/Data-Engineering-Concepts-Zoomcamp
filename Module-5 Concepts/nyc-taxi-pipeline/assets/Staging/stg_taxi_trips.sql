/*@bruin

name: staging.stg_taxi_trips
type: bq.sql

depends:
  - ingestion.trips
  - ingestion.payment_lookup

materialization:
  type: table
  strategy: time_interval
  incremental_key: pickup_datetime
  time_granularity: timestamp

columns:
  - name: pickup_datetime
    type: timestamp
    primary_key: true
    checks:
      - name: not_null

  - name: dropoff_datetime
    type: timestamp
    primary_key: true
    checks:
      - name: not_null

custom_checks:
  - name: row_count_greater_than_zero
    query:  |
      SELECT CASE WHEN COUNT(*) > 0 THEN 1 ELSE 0 END
      FROM staging.stg_taxi_trips
    value: 1

@bruin*/

SELECT
    t.taxi_type,
    CAST(t.vendor_id AS INTEGER) AS vendor_id,
    
    -- Handle Yellow (tpep) columns
    CAST(t.pickup_datetime AS TIMESTAMP) AS pickup_datetime,
    CAST(t.dropoff_datetime AS TIMESTAMP) AS dropoff_datetime,
    
    CAST(t.passenger_count AS INT64) AS passenger_count,
    CAST(t.trip_distance AS FLOAT64) AS trip_distance,
    CAST(t.total_amount AS FLOAT64) AS total_amount,
    
    COALESCE(p.payment_type_name, 'Unknown') AS payment_type_name

FROM ingestion.trips t
LEFT JOIN ingestion.payment_lookup p 
    ON t.payment_type = p.payment_type_id

-- 1. The Incremental Magic
WHERE CAST(t.pickup_datetime AS TIMESTAMP) >= '{{ start_datetime }}'
  AND CAST(t.dropoff_datetime AS TIMESTAMP) < '{{ end_datetime }}'
-- 2. The Deduplication Magic
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY t.pickup_datetime, t.dropoff_datetime
    ORDER BY t.pickup_datetime
) = 1