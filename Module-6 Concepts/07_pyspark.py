from dotenv import load_dotenv

load_dotenv()

import argparse

import pyspark 
from pyspark.sql import SparkSession
from pyspark.sql import functions as F


parser = argparse.ArgumentParser()

parser.add_argument('--input_green', required=True)
parser.add_argument('--input_yellow', required=True)
parser.add_argument('--output', required=True)

args = parser.parse_args()


input_green = args.input_green
input_yellow = args.input_yellow
output = args.output

spark = SparkSession.builder \
    .appName('test') \
    .config("spark.jars.packages", "com.google.cloud.spark:spark-4.0-bigquery:0.44.1") \
    .getOrCreate()


# spark.conf.set('temporaryGcsBucket', 'module-6_bucket') where 'module-6_bucket' is a bucket_name

df_green = spark.read \
    .option("recursiveFileLookup", True) \
    .parquet(input_green)
df_green = df_green \
    .withColumnRenamed('lpep_pickup_datetime', 'pickup_datetime') \
    .withColumnRenamed('lpep_dropoff_datetime', 'dropoff_datetime')


df_yellow = spark.read \
    .option("recursiveFileLookup", True) \
    .parquet(input_yellow)
df_yellow = df_yellow \
    .withColumnRenamed('tpep_pickup_datetime', 'pickup_datetime') \
    .withColumnRenamed('tpep_dropoff_datetime', 'dropoff_datetime')

common_columns = []

yellow_columns = set(df_yellow.columns)

for col in df_green.columns:
    if col in yellow_columns:
        common_columns.append(col)

df_green_sel = df_green \
    .select(common_columns) \
    .withColumn('service_type', F.lit('green'))

df_yellow_sel = df_yellow \
    .select(common_columns) \
    .withColumn('service_type', F.lit('yellow'))

df_trips_data = df_green_sel.unionAll(df_yellow_sel)

df_trips_data.createOrReplaceTempView('trips_data')

df_result = spark.sql("""
SELECT
    -- Revenue Grouping
    PULocationID AS revenue_zone,
    service_type, 

    -- Revenue Calculation
    SUM(fare_amount) AS revenue_fare,
    SUM(extra) AS revenue_extra_amount,
    SUM(mta_tax) AS revenue_mta_tax,
    SUM(tip_amount) AS revenue_tip_amount,
    SUM(tolls_amount) AS revenue_tolls_amount,
    SUM(improvement_surcharge) AS revenue_improvement_surcharge,
    SUM(total_amount) AS revenue_total_amount,
    SUM(congestion_surcharge) AS revenue_congestion_surcharge, 

    -- additional calculations
    AVG(passenger_count) AS avg_passenger_count,
    AVG(trip_distance) AS avg_trip_distance

FROM 
    trips_data
GROUP BY 
    1, 2
""")

df_result.write.format('bigquery') \
    .option('table', output) \
    .option('writeMethod', 'direct') \
    .save()