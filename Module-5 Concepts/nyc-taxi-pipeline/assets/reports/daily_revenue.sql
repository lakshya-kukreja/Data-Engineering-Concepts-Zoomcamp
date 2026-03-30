/*@bruin
name: reports.daily_revenue
type: bq.sql

depends:
  - staging.stg_taxi_trips

materialization:
  type: table
  strategy: create+replace

columns:
  - name: trip_date
    type: date
  
  - name: payment_type_name
    type: varchar

  - name: total_trips
    type: integer

  - name: total_revenue
    type: float

@bruin*/

SELECT CAST(pickup_datetime AS DATE) AS trip_date,
payment_type_name, COUNT(*) AS total_trips, 
ROUND(SUM(total_amount), 2) AS total_revenue,
ROUND(AVG(trip_distance), 2) AS avg_trip_distance

FROM staging.stg_taxi_trips

WHERE pickup_datetime IS NOT NULL
GROUP BY 1, 2
ORDER BY trip_date DESC, total_revenue DESC;