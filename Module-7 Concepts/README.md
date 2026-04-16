when you run producer.py the terminal should somewhat looks like this:
![terminal@producer.py](./images/1.png)

## Flink's Entry:

- Now, we move to the second half of the architecture: Stream Processing.

### The "Why": Making Sense of the River
-   Right now, Redpanda is acting like a fast-moving river of raw JSON bytes. If you don't do anything with it, the data will just flow by and eventually disappear (based on Redpanda's retention policies).

-   You need to build a system that stands in the river, catches the data, calculates real-time metrics (like "How many trips happened in the last 5 minutes?"), and sends those cleaned metrics to a final destination (like a database or dashboard).

The "What": PyFlink (The Smart Robot)
-   To do this, we will use PyFlink.

While your producer was a simple loop that pushed data, your Flink job is a continuous engine that pulls data. Every Flink job in the industry follows the exact same three-step anatomy:



1. The Imports
```python
import os
from pyflink.datastream import StreamExecutionEnvironment
from pyflink.table import StreamTableEnvironment, EnvironmentSettings
```
<details><summary>Click Explaination:</summary>

- `StreamExecutionEnvironment`: This is the "Brain" of Flink. It manages the entire lifecycle of your application. It knows where the data is coming from and where it needs to go.

- `StreamTableEnvironment`: This is the "Translator." Flink can work with raw data streams, but it's much easier to write SQL-like queries. This object lets you treat your data stream as a temporary table so you can query it using SQL.

- `EnvironmentSettings`: This tells Flink *how* to run. We specifically set `.in_streaming_mode()` because we are processing data as it arrives (not in big batches).

</details>

2. Setting Up the Flink Environment
```python
env = StreamExecutionEnvironment.get_execution_environment()
settings = EnvironmentSettings.new_instance().in_streaming_mode().build()
t_env = StreamTableEnvironment.create(env, environment_settings=settings)
```
<details><summary>Click Explaination:</summary>
-   env = ...: Initializes the base execution environment. This tells Flink to get ready to run a job.

-   settings = ...: Flink can run in either "Batch" mode (processing historical data all at once) or "Streaming" mode (processing live data continuously). This line explicitly tells Flink to run in streaming mode.

-   t_env = ...: Creates the Table Environment (t_env) by combining the base execution engine (env) with the streaming settings. You will use t_env to write your SQL queries later.
</details>

3. Adding the Kafka Connector (The Crucial Step)
```python
jar_path = f"file://{os.path.join(os.path.abspath(os.path.dirname(__file__)), 'flink-sql-connector-kafka-1.17.2.jar')}"
t_env.get_config().get_configuration().set_string(
    "pipeline.jars", jar_path
)
```
<details><summary>Click Explaination:</summary>
By default, Flink does not know how to talk to Apache Kafka. It needs a translator, which comes in the form of a Java Archive (.jar) file.

-   os.path...: This long line dynamically figures out exactly where your Python script is currently located on your computer. It then builds a full file path pointing to flink-sql-connector-kafka-1.17.2.jar, assuming that file is sitting in the exact same folder as your Python script.

-   t_env.get_config()...set_string(...): This injects that .jar file directly into the Flink environment's configuration under the setting "pipeline.jars". Now, when you try to read from or write to Kafka, Flink knows exactly where to find the code to do it.
</details>

4. The Execution Block
```python
print("Flink Environment setup complete. Ready to process streams!")

if __name__ == '__main__':
    main()
```
<details><summary>Click Explaination:</summary>

The print statement simply confirms the setup finished without crashing.

if __name__ == '__main__': is a standard Python safeguard. It ensures that the main() function only runs if you execute this script directly (e.g., python my_script.py), rather than if you import this file into another Python script.

</details>

```bash
docker exec -it redpanda-1 rpk topic consume green-trips -o oldest
```
- this command can be used to check if the "topic" is left in the running container which is created yesterday.

- for my case I don't seem to have any output that means I need to run the producer.py file again.

- Although I will look for it later that how to set a time period to retain it, if it is possible somehow

- Now after running this command again just after producer.py the terminal should display :
![terminal@producer.py](./images/2.png)

- Now after that successful execution of data_job.py we'll get this as output
![terminal output of data_job.py](./images/3.png)

&#10071; you can see that the command is not completed yet until or the script is not been done yet as we mentioned .wait() at the end to make it wait for the other data to come in a stream.

- So earlier I mentioned connector as print to print the data in the terminal iteself and this was just to check if our pipeline is working well for stream processing 

- Now we'll move on to adding Postgres as the databse to store our live data stream

### Postgres Configuration in Stream Processing

#### updation of docker-compose.yaml file to create the environment first
In the industry, the golden rule of deployment is: "Infrastructure Precedes Application." You never build a bridge (download the JARs) or turn on the water (run Flink) until you have fully dug and secured the Reservoir (the database). If you start the application first, it will violently crash looking for a database port that doesn't exist yet.

Therefore, we are going to start with Spinning up the Postgres container using "Infrastructure as Code" (IaC).





## What we have left to cover:
1. Event Time & Watermarks (The "Time" Problem):
Right now, your Flink job treats lpep_pickup_datetime as just a STRING. But in streaming, time is everything. What happens if a taxi driver's app loses cell service and sends the trip data 10 minutes late? The workshop requires you to define **Watermarks**—a system that tells Flink how long to wait for late data before closing out calculations.

2. Windowed Aggregations (The Analytics)
Right now, you are just filtering rows (WHERE total_amount > 10). The workshop requires you to do real-time aggregations. Specifically, you need to learn how to use:

- Tumbling Windows: Grouping data into fixed, non-overlapping blocks (e.g., "Count the total trips per PULocationID every 5 minutes").

- Session Windows: Grouping data by activity gaps (e.g., "Group trips as long as they arrive within 5 minutes of each other").

3. Flink JobManager & The Web UI (Production Deployment)
Right now, you are running Flink locally via uv run. In the workshop, the goal is to submit your job to the **Flink JobManager container** (using flink run -py) and monitor its performance graph using the Flink Web UI on localhost:8081.

#### to know: "How much money did our taxis make every 5 minutes?"

1. How the 2020 Data works (Event Time):
Flink will group the data into consecutive 5-minute blocks (e.g., 08:00 to 08:05, then 08:05 to 08:10).
<details>
However, because we told Flink to use Event Time (the timestamps written inside the 2020 data), Flink ignores the clock on your wall. It will process the data as fast as your computer can read it. It will "fast-forward" through the year 2020, calculating 5-minute sums and dumping them into PostgreSQL instantly. You will see days or weeks worth of 5-minute windows calculated in just a few seconds.
</details>

2. How Current Live Data would work:
If you hooked your Producer up to the live, real-time NYC Taxi API today, the timestamps inside the data would match the clock on your wall.
<details>
Flink would sit quietly, accumulating trips as they happen. Exactly every 5 real-world minutes, it would close the window, run the SUM(), push the single revenue number to PostgreSQL, and then start accumulating for the next 5 minutes.

This is the magic of Apache Flink: **The exact same Python script works for fast-forwarding through historical data AND processing live reality.**
</details>


#### Changes need to make:

Step 1: The New Reservoir Table:
- Since we are no longer storing individual trips, but rather 5-minute revenue summaries, we need a new table in PostgreSQL.
```bash
docker exec -it postgres-1 psql -U root -d taxi_db
```
Paste this in terminal to create the aggregation table, then type \q to exit:
```SQL
CREATE TABLE windowed_revenue (
    window_start TIMESTAMP,
    window_end TIMESTAMP,
    total_revenue FLOAT8
);
\q
```

Step 2: Update the PyFlink SQL
We are going to make three massive upgrades to your flink/data_job.py file:

- The Source: We will convert your string timestamp into a real TIMESTAMP, and apply a WATERMARK.

- The Sink: We will point it to the new windowed_revenue table.

- The Logic: We will use TUMBLE to group the data into 5-minute buckets and SUM the revenue.

Step 3:

Terminal 1: Run Flink
```bash
uv run flink/data_job.py
```

Terminal 2: Run Producer
```bash
uv run producer.py
```

Wait for the producer to finish sending a batch of data, then log back into Postgres and check your new table:

```bash
docker exec -it postgres-1 psql -U root -d taxi_db -c "SELECT * FROM windowed_revenue ORDER BY window_start LIMIT 10;"
```

The Catcher(Flink) vs. The Pitcher(Producer)
<details>
- Terminal 1 (Flink): When you run the Flink job, it connects to Redpanda, registers its consumer group, and officially "puts its glove up." Flink will print "Starting the Stream Processing Job..." and then pause, quietly listening to the topic. It is now perfectly positioned to catch the data the millisecond it arrives.

- Terminal 2 (Producer): Once the catcher is ready, you run the producer. It starts throwing high-speed data at Redpanda. Because Flink is already waiting, it instantly grabs those messages, calculates the 5-minute windows, and pushes them to PostgreSQL. You get to watch the pipeline work in beautiful, real-time synchronization.

What happens if you accidentally run the Producer first? Does the data disappear into the void?

In many poorly designed systems, yes. But because you engineered your Flink SQL with this specific line:
'scan.startup.mode' = 'earliest-offset'
</details>


if want to delete topic or in-case of incomplete/wrong creation:
```bash
docker exec -it redpanda-1 rpk topic delete green-trips 
```

```bash
docker exec -it redpanda-1 rpk topic create green-trips 
```

- replace green-trips with your topic-name


&#128247; I was using the same groupid which i was using earlier which was not good because then "Redpanda replied it is already occupied". And hence my table was empty due to the unestablished connection of window-script

- **We have to add an idle-timeout to Flink. This tells Flink, "If a lane is quiet for 2 seconds, ignore it and keep the clock moving forward."**

[!window_job.py](./flink/window_job.py)
![windowed_revenue](./images/9.png)


<details><summary>CODE EXPLAINATION</summary>

# PyFlink Streaming Pipeline: Core Concepts

This document outlines the foundational concepts and technical decisions used in building the real-time data streaming pipeline with Apache Flink, Redpanda (Kafka), and PostgreSQL.

---

## 1. The Flink Execution Environment
* **`t_env` (Table Environment):** This is the core engine/brain of the Flink job. It holds configurations, manages memory, and keeps track of all registered tables.
* **`t_env.execute_sql()`:** The command used to submit a SQL string to the Table Environment. It translates raw SQL text into an actual execution plan that Flink's Java engine runs.

## 2. Virtual Tables (DDL)
Within the Flink script, we create **Virtual Tables** (Metadata Catalogs) rather than physical database tables.
* **`source_ddl`:** Tells Flink *how to read* data. It maps the incoming Redpanda data stream to a structured table format so it can be queried.
* **`sink_ddl`:** Tells Flink *how to write* data. It maps a virtual Flink table to a physical PostgreSQL database table. *(Note: Flink does not create the physical table in Postgres; it only creates the map to it).*

## 3. JAR Files (Java Archives)
Because core Flink is kept lightweight, it uses JAR files as "plugins" to gain external capabilities:
* **`flink-sql-connector-kafka`:** The Network Bridge. Teaches Flink how to connect to Redpanda/Kafka topics.
* **`flink-json`:** The Translator. Teaches Flink how to unpack raw byte streams into readable JSON.
* **`flink-connector-jdbc-core` & `jdbc-postgres`:** The Database Adapters. Teaches Flink how to speak the generic JDBC database language, and specifically the Postgres dialect.
* **`postgresql` driver:** The actual communication wire. This is the official driver used to send the insert commands over the network to port `5432`.

## 4. Path Encoding and Classpaths
* **`as_uri()`:** Converts a raw local file path into a Java-safe web format (e.g., `file:///home/...`). Most importantly, it safely encodes spaces in directory names (e.g., `Module-7 Concepts` becomes `Module-7%20Concepts`). Without this, the Java engine misreads the path and crashes.
* **JAR Load Order:** The chronological order of the JAR paths does **not** matter. When passed to `pipeline.jars`, Flink drops them all into an unordered pool called the "Classpath." Flink simply searches this pool for the required tool when needed.

---

## 5. Time and Windowing

### Fractional Precision: `TIMESTAMP(3)`
The `3` defines the fractional precision of the seconds (milliseconds). In data engineering, time requires high precision:
* `TIMESTAMP(0)` = Seconds precision (`17:05:55`)
* **`TIMESTAMP(3)` = Millisecond precision (`17:05:55.123`)**
* `TIMESTAMP(6)` = Microsecond precision (`17:05:55.123456`)

> **Why we use 3:** Redpanda and Kafka track events down to the exact millisecond they arrive. Using `TIMESTAMP(3)` guarantees that PostgreSQL allocates enough space to store the exact millisecond the Flink window started and ended, preventing data truncation errors.

### The `TUMBLE` Function
`TUMBLE` is a function that chops a continuous stream of data into **fixed, non-overlapping blocks of time**. 

In a traditional batch database, you can run `SUM(revenue)` to get a single total. In a stream, the data never stops, so a standard `SUM()` would run infinitely. We solve this using a Tumbling Window:
1. Flink opens a "bucket" (e.g., from `12:00` to `12:05`).
2. Every record/event that occurs goes into that bucket.
3. The absolute millisecond the clock hits `12:05`, Flink "tumbles" the bucket over, calculating and dumping that 5-minute sum into PostgreSQL.
4. It immediately opens a brand new, empty bucket for `12:05` to `12:10`.

Because the windows tumble end-over-end, **no two windows overlap**, ensuring every single event belongs to exactly one calculated bucket. *(Note: Contrast this with a `HOPPING` window, which acts like a rolling average and allows overlapping data).*
</details>

















---------------------------------------
### Now, what’s next?
1. The Visualization Path (Business Intelligence)
- Data sitting in a black-box database is useless to a manager. You need to connect a dashboard.

- The Task: Use the pgAdmin container you already spun up (it's running on localhost:8080).

- The Goal: Log in, connect to your Postgres server, and use the built-in "Dashboard" or "Query Tool" to create a simple bar chart showing total revenue per vendorid. This simulates what a data analyst does with the pipes you built.

2. The Analytical Path (Windowing & Aggregation)
- Right now, you are just filtering rows (moving data from A to B). Real streaming power comes from aggregations over time.

- The Concept: Instead of just "Trips > $10", what if you wanted to know "Total Revenue per Vendor every 5 minutes"?

- The Task: You would update your Flink SQL to use a TUMBLE window. This is the "final boss" of Flink.

3. The Automation Path (Kestra / Airflow)
- In production, you wouldn't manually run uv run producer.py. You would use an orchestrator.

- The Task: Since you used Kestra in earlier modules, you could create a flow that automatically triggers your producer script and monitors the Flink job.  