from pyspark.sql import SparkSession
import time

spark = SparkSession.builder \
    .master("local[*]") \
    .appName('test') \
    .getOrCreate()

print(f"spark version: {spark.version}")

df = spark.range(10)
df.show()

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("Stopping Spark...")
    spark.stop()