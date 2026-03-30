/*@bruin
name: reports.gcp_ai_agent
type: bq.sql

materialization:
  type: table
  strategy: create+replace

depends:
  - staging.stg_taxi_trips
@bruin*/

SELECT pickup_datetime, total_amount, ml_generate_text_result as ai_analyis

FROM ML.GENERATE_TEXT(
  MODEL `de-zoomcamp-2-485306.staging.taxi_ai_model`,
  (
    SELECT pickup_datetime, total_amount, 
    CONCAT(
      'Act as a taxi fraud detection system. ',
      'Distance: ', trip_distance, ' miles. ',
      'Total Cost: $', total_amount, '. ',
      'Passengers: ', passenger_count, '. ',
      'Does this fare look mathematically suspicious or fraudulent? Answer in one short sentence.'
    ) AS prompt
    FROM `staging.stg_taxi_trips`
    LIMIT 10
  ),
  STRUCT(0.2 AS temperature)
);