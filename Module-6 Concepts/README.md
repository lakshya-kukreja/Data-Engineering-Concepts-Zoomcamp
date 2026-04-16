# BATCH Processing

## Data Processing Comparison: Batch vs. Stream

| Feature | Batch Processing | Stream Processing |
| :--- | :--- | :--- |
| **Data Scope** | Processes all available data in a set. | Processes the most recent data received. |
| **Data Size** | Large blocks of data. | Individual records or micro-batches. |
| **Latency** | High (minutes to hours). | Low (milliseconds to seconds). |
| **Complexity** | Generally simpler to implement. | More complex (handling out-of-order data). |
| **Analysis** | Complex joins and deep historical trends. | Simple patterns or time-windowed aggregations. |


## Application: Batch vs. Stream Processing

| Industry | Batch Processing Example | Stream Processing Example |
| :--- | :--- | :--- |
| **Banking** | Monthly credit card statements and interest calculations. | Fraud detection (blocking a card the moment a suspicious txn occurs). |
| **E-commerce** | Generating a report of the top-selling products of the month. | Real-time price updates or "People also bought" recommendations. |
| **Ride-Hailing** | Calculating driver payouts at the end of the day or week. | Surge pricing updates and real-time GPS tracking. |
| **IoT / Sensors** | Analyzing daily power consumption trends for a smart city. | Monitoring a nuclear reactor for immediate temperature spikes. |
| **Social Media** | Aggregating view counts for "Year in Review" videos. | Real-time trending topics and hashtag tracking. |

![Batch Processing](images/2.png)

## Workflow
![Batch Workflow](images/1.png)
```
Data Source (Lake/CSV) -> Ingestion/Processing -> Transformation (SQL/DBT) -> Distributed Processing (Spark) -> Final Output (Python)
```

# 🚀 What is Apache Spark?
Apache Spark is a distributed data processing engine used to process **large-scale data** efficiently.

💡 Core idea
- It does NOT store data
- It processes data (like a CPU for big data systems)

⚙️ How it works (mentally visualize this)
- Data sits in a data lake (S3, GCS, local files)
- Spark pulls data into executors (workers)
- Processes it in parallel
- Writes results back

👉 This is why it’s called an engine

🧠 Key Features (from video)
Distributed → runs on clusters (100s of machines)
Multi-language:
- Scala (native)
- Python → PySpark (most used)
Supports:
- Batch processing ✅ (focus of video)
- Streaming ⚡ (real-time)

## detailed-workflow
```mermaid
A[Raw Data] --> B[(Data Lake)] --> C{SQL Processing} --> D{Spark Processing} --> E[ML / Advanced Logic] --> F[(Data Warehouse)]
```

<details><summary> Click: for details </summary>

🧩 Step-by-step Data Workflow
1. 📥 Raw Data Ingestion

- Data comes from:
    - APIs
    - Logs
    - Databases
- Stored in:
    - Data Lake (S3 / GCS)

👉 Format:

-   Parquet
-   CSV
-   JSON

2. 🧹 Initial Processing (SQL tools)

Tools:

-   Athena / Presto / BigQuery

💡 Used for:

-   Filtering
-   Joins
-   Aggregations

👉 WHY SQL here?

-   Simple
-   Fast
-   Easy to maintain

3. ⚡ Advanced Processing with Spark

This is where Spark shines.

Use Spark when:

-   Logic is too complex for SQL
-   Need:
    -   Machine Learning
    -   Custom transformations
    -   Pipelines
    -   Modular code

4. 🤖 ML Model Training (Optional but important)

-   Spark processes large datasets
-   Train models using:
    -   PySpark
    -   ML libraries

5. 🔮 Model Inference (Prediction)

-   Use trained model
-   Apply on new data using Spark

6. 📤 Store Results

-   Back to:
    -   Data Lake
    -   Data Warehouse

</details>


# Installation (Linux Based)
## Jupyter notebook linux installation:

```bash
uv init

uv tool install jupyter --with jupyterlab

uv add pyspark findspark ipykernel

uv run python -m ipykernel install --user --name=spark-env --display-name "Python (Spark)"
```

- if you find any error in 2nd command
```bash
uv tool install jupyterlab --with notebook
```




# Few Fundamentals of Pyspark:
 PySpark DataFrames are lazily evaluated. They are implemented on top of RDDs. When Spark transforms data, it does not immediately compute the transformation but plans how to compute later. When actions such as collect() are explicitly called, the computation starts. 


```python
spark = SparkSession.builder \
    .master("local[*]") \
    .appName('test') \
    .getOrCreate()
```
<details><summary>PySpark applications start with initializing SparkSession which is the entry point of PySpark as below.
- Click: for details </summary>

1. SparkSession.builder
-   Purpose: This initiates the "Builder" interface.
-   What it does: Instead of creating a session with a giant constructor full of confusing arguments, Spark uses this builder to let you chain configuration methods one by one.

2. .master("local[*]")
-   Purpose: Defines where the application will run (the cluster manager).
-   What it does: * local: Runs Spark on your laptop/local machine rather than a remote cluster.
-   [*]: This is a wildcard telling Spark to use all available CPU cores on your machine. If you used local[2], it would only use two cores.
-   In Production: You would usually see a URL here (like spark://master-url:7077) or yarn / k8s.

3. .appName('test')
-   Purpose: Assigns a human-readable name to your job.
-   What it does: This name shows up in the Spark UI (usually at localhost:4040). It’s incredibly helpful for identifying your specific job if you are running multiple applications on a shared cluster.

4. .getOrCreate()
-   Purpose: The "Execution" step of the builder.

-   What it does: * It first checks if there is already a SparkSession running in your environment.

-   If one exists, it returns that existing session.

-   If not, it creates a brand new one based on the settings you provided above.

-   This prevents you from accidentally trying to start multiple Spark contexts in the same notebook or script, which can cause resource conflicts.
</details>

test your spark installation:

-   create a file name test.py
-   add the following code to it:

```python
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
```

step-1: run command 
```bash
uv run python test.py
```

step-2: setup port -> go to ports -> add new port -> 4040 -> save

step-3: got to link that redirects you to the localhost port 4040


## Exercise with Jupyter notebook:

- now do the same exercise with the jupyter notebook

### commands to follow:

```bash
jupyter-lab
```
- In order to save my disk space I didn't extract the complete compressed file 
as spark is capable of directly work with compressed version.

&#9888; it is not common practice to change the appName for every individual file within the same project.

&#9888; In our code, we use !gzip -dc. Note that Spark can read .csv.gz files directly without you manually unzipping them. In the industry, we rarely unzip files on the local drive because we don't want to run out of disk space; we let Spark stream the compressed data directly.

&#9888; due to the clash in the versions of the system/wsl installed python and the uv version we need to force the sprk to follow uv version while performing "udf"
-   for this this code needs to be there in the file:
```python
import os
import sys

os.environ('PYSPARK_PYTHON') = SYS.
os.environ('PYSPARK_DRIVEN_PYTHON') = 
```

for complete code refer:
[code!](./04_pyspark.ipynb)

-   in the above code after running the cell that creates session for spark you can open "localhost:4040"

-   and if facing any issue can write a statement in a cell and run it:

```code
!hostname -I
```
-   then write in a format similar to that "http://172.28.15.10:4040" based on your output.

## Exercise-2 is to transform the raw parquet file by defining schema, perform suitable merge and finally load or save as a new dataset locally

for complete code refer:
[code!](./06_pyspark.ipynb)

## Exercise-3 is to perform the Transformation and Load into the Google Bigquery

for complete code refer:
[code!](./07_pyspark.py)


- By default, PySpark only knows how to read and write standard formats like CSV, JSON, and Parquet. To talk to Google BigQuery, Spark needs a special plugin (a Java JAR file) called the Spark-BigQuery Connector.

- When we run this code later on a cloud cluster (like Google Dataproc), that connector is pre-installed. But since we are running this locally on our machine, we have to tell Spark to download it.

- The Fix: We need to add a .config() line that tells Spark to fetch the BigQuery package.

```python
spark = SparkSession.builder \
    .appName('test') \
    .config("spark.jars.packages", "com.google.cloud.spark:spark-4.0-bigquery:0.44.1") \
    .getOrCreate()
```
**(Note: 4.0 is the Scala version Spark runs on, and 0.44.1 is a stable connector version that plays nicely with most modern Spark setups).**

Although here earlier I was trying to load into gcs bucket then into bigquery but after so many trials I was unable to complete this task, so instead i choose a more mordern approach to directly load data into bigqery by just adding **.option('writeMethod', 'direct')**

so change the last part of the script to :
```python
df_result.write.format('bigquery') \
    .option('table', output) \
    .option('writeMethod', 'direct') \
    .save()
```

to run this script run following set of commands in bash:
```bash
uv run python 07_pyspark.py \
    --input_green "data/pq/green/2021/" \
    --input_yellow "data/pq/yellow/2021/" \
    --output "[dataset_name].revenue_report"
```
replace [dataset_name] with the name of dataset you created in bigquery

![bigquery_upload](./images/5.png)

## RDDs(Resilient Distributed Datasets)
### The Roadmap of the RDDs:
![What are RDDs](./images/6.png)

![RDD](./images/7.png)
![RDD](./images/8.png)
![RDD](./images/9.png)
![RDD](./images/10.png)
![RDD](./images/11.png)

### Purpose of the Exercise
- The primary goal is to teach you how to:
    - Transition from structured DataFrames to unstructured RDDs.
    - Perform Map-Reduce operations manually using reduceByKey.
    - Integrate Pandas logic within Spark using mapPartitions for efficient batch processing (useful for ML model inference).
    - Convert RDDs back into structured DataFrames by applying schemas.

### Outcome
- By the end of this exercise, you will have:
    - A Revenue Report: An aggregated dataset showing total revenue and trip counts per hour, per taxi zone.
    - A Prediction Dataset: A distributed dataset where a Python/Pandas function (simulating an ML model) has predicted trip durations based on distance.

### Code Implication

- Since the data I was using earlier does not contain any datetime related information so no for this exercise I am going to use another dataset that contains datetime related information. And one such dataset is present in my google cloud bucket.

