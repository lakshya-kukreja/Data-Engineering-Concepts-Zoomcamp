SELECT pickup_locationid, dropoff_locationid, fare_amount
FROM {{ ref('fact_trips') }}
WHERE fare_amount < 0