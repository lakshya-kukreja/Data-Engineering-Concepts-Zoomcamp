with green_taxi as 
(
    SELECT *, 'GREEN' AS service_type 
    FROM {{ref('stg_green_tripdata')}}
),

yellow_taxi as 
(
    SELECT * , 'YELLOW' AS service_type
    FROM {{ ref('stg_yellow_tripdata') }}
),

trips_unioned as 
(
    SELECT * FROM green_taxi
    UNION ALL
    SELECT * FROM yellow_taxi
),

dim_zones AS (
    SELECT * FROM {{ ref('dim_zones') }}
    WHERE borough != 'Unknown'
)

SELECT trips_unioned.*, pickup_zone.borough AS pickup_borough, 
pickup_zone.zone AS pickup_zone ,dropoff_zone.borough AS dropoff_borough,
dropoff_zone.zone AS dropoff_zone

FROM trips_unioned INNER JOIN dim_zones AS pickup_zone
ON trips_unioned.pickup_locationid = pickup_zone.locationid
INNER JOIN dim_zones AS dropoff_zone
ON trips_unioned.dropoff_locationid = dropoff_zone.locationid