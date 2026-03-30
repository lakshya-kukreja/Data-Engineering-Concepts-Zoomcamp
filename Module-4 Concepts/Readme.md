# Concept Explorer : DBT-CORE
This guide walks you through setting up dbt to work with the BigQuery data warehouse you created in Module 3.

## Setup Virtual Environment :
<details>
<summary>CLICK for Details</summary>
1. It Prevents "Dependency Hell" (Version Conflicts)

Imagine you are building two different projects on your laptop:

    - Project A (from 2022): Needs pandas version 1.0 and dbt-core version 1.2.

    - Project B (from 2026): Needs pandas version 2.2 and dbt-core version 1.7.

    If you install packages globally (straight to your operating system), Project B will overwrite Project A's tools. Suddenly, Project A stops working entirely. Virtual environments solve this by giving every single project its own private toolbox.

2. It Protects Your Operating System
Your computer (especially Linux/Ubuntu via WSL) actually relies on Python to run its own internal background tasks. If you use global pip install commands to upgrade or change packages, you might accidentally overwrite a tool that Ubuntu needs to function properly. By using a virtual environment, you guarantee that you are only messing with your project's files, keeping your OS completely safe.

3. It Makes Your Code Reproducible
If you want to share your taxi_rides_ny project with a teammate (or deploy it to the cloud), they need to know exactly which versions of the tools you used. Because everything is contained in a virtual environment, you can easily export a list of those exact tools. When your teammate downloads your code, they can recreate the exact same bubble on their machine in seconds.

4. Effortless Clean-Up
If you make a massive mistake, install the wrong tools, or simply finish the project and want to free up space, you do not have to hunt down hidden files across your hard drive. You literally just delete the .venv folder, and the entire environment is gone without leaving a trace.

5. It Fixes "Command Not Found" Errors
As you just experienced, installing tools globally often hides the executable files in weird system folders that your terminal doesn't know how to find. When you activate a virtual environment, it automatically reroutes your terminal's search path to look inside the bubble first. That is why your terminal will now magically understand what the dbt command is!

</details>
--

1_Create Virtual Environment:
```bash
uv venv
```
2_Activate it:

```bash
source .venv/bin/activate
```

3_Install dbt inside the environment:
```bash
uv pip install dbt-core dbt-bigquery
```

3_Initiate dbt with "Project_Name":
```bash
dbt init taxi_rides_ny
```



#### What to choose and why (oauth vs service_account)
![init](./mod-4.1/1.png)

You should type **2** and hit Enter to select service_account.

Here is why:

- Option 1 (oauth): This uses your personal Google account. It usually tries to open a web browser for you to log in. Because you are working inside WSL (a Linux subsystem), getting the browser popup to work correctly can sometimes be a massive headache.

- Option 2 (service_account): This uses a JSON key file. It acts as a "bot" account with specific permissions to access BigQuery. This is the industry standard for Data Engineering. Since you are working through the Data Engineering Zoomcamp, you likely already created a Service Account in Google Cloud Platform (GCP) and downloaded its .json key file to your machine during the earlier modules (when setting up Terraform or Mage).

- for GCP Service Account JSON file : type **/mnt/** before your path which is not in **WSL**

    1. keyfile: It will ask for the path to your keyfile. You need to provide the absolute path to where your GCP Service Account JSON file is stored inside WSL.
(Example: /home/asus/keys/my-gcp-keys.json)

    2. project: This is your GCP Project ID. You can find this on the homepage of your Google Cloud Console.
(Example: de-zoomcamp-2026-12345)

    3. dataset: This is the name of the BigQuery dataset where you want dbt to build your new tables and views. You can name it something like dbt_lakshya or trips_data_all (if that dataset already exists in your BigQuery).

    4. threads: This asks how many queries dbt is allowed to run at the exact same time. Type 4 and hit Enter.

    5. job_execution_timeout_seconds: Just hit Enter to accept the default (300 seconds).

    6. location: This must match exactly where your BigQuery dataset is located. If you chose the default US multi-region in GCP, type US. If you chose London, type europe-west2.

Run the connection test
```bash
dbt debug
```
  --  

**IF YOU WANT TO HAVE SOME COFFEE IN BETWEEN OF YOUR WORK AND YOU SLEEP/SHUT YOUR SYSTEM OR SOMEHOW WSL GETS RESTARTED THEN YOU WILL BE OUT OF YOUR "venv BUBBLE" THEN DON'T WORRY JUST RESTART THIS BUBBLE BY TYPING THE COMMAND:**

```bash
source ../.venv/bin/activate
```

## dbt Project Structure : 

### `analysis/`
- A place for **ad-hoc SQL scripts** that you don't necessarily want to share with stakeholders
- Not heavily used by everyone, but handy for things like **data quality reports** or **administrative checks**
- Think of it as a scratchpad — if you want to investigate how bad a data quality issue is, drop a SQL script here

### `dbt_project.yml`
- **The most important file in a dbt project**
- Every time you run a dbt command, dbt looks for this file first — if it's missing, the command fails
- Key things it contains:
  - Project name
  - Profile name (must match your `profiles.yml` — critical for dbt Core users)
  - Default materializations
  - Variables
- Also a place to set project-wide defaults and configuration

> 📄 [dbt_project.yml reference](https://docs.getdbt.com/reference/dbt_project.yml)

### `macros/`
- Macros behave like **reusable functions** (similar to Python functions or UDFs)
- Use them when you find yourself **repeating the same SQL logic** in multiple places, or when you want to **encapsulate a piece of logic** in one place
- Benefits:
  - Easier to test (you're testing a small, isolated chunk)
  - If a definition changes, you only update it in one place
- Common use cases:
  - **Calendar conversions** (e.g. converting standard dates to a company's fiscal calendar)
  - **Tax rates or regulatory definitions** that might change over time
  - Any reusable business logic that shouldn't be duplicated across models

> 📄 [Jinja and macros](https://docs.getdbt.com/docs/build/jinja-macros)

### `models/`
- The **most important directory** — this is where all your SQL transformation logic lives
- dbt suggests breaking it into **three subfolders** (see below)

### `README.md`
- Standard project documentation — the first thing someone sees when they open your project
- dbt creates a default one, but most teams customize it
- Good things to include:
  - How to run the project
  - Whether you need credentials or onboarding
  - Contact information
  - Installation/setup guides

### `seeds/`
- Considered a **quick-and-dirty** approach — if you have the option, it's better to load data properly at the source

- ### What seeds are
  - A way to **upload a CSV file** and make it available as a dbt model
  - You drop the CSV into the `seeds/` directory, run `dbt seed`, and it becomes queryable just like any other model
  - You reference it with `{{ ref('filename') }}` — same as any other model

- ### When to use them
  - **Lookup tables** that don't exist anywhere in your warehouse yet
  - Cases where you don't have write permissions to load data properly
  - Quick experiments or local testing before committing to a proper data load
  - Small, static datasets
  - Showing a stakeholder something before fully committing to a data load


- ### When NOT to use them
  - **Never commit confidential data** — seeds go into your git repo
  - Keep the data **small** — large CSVs in git will slow down pulls and pushes
  - If you have the option to load the data properly at the source, do that instead. Seeds are a quick-and-dirty workaround


> 📄 [Seeds](https://docs.getdbt.com/docs/build/seeds)

### `snapshots/`
- Solves a specific problem: a source table has a column that **overwrites itself**, but you need to **keep the history**
- Example: an `orders` table with a `current_status` column that only ever shows the latest status. For analytics, you want to know *when* each status changed
- How it works: a snapshot takes a **"picture" of a table at a point in time**. Each time you run it, if a value has changed, a new row is recorded with a timestamp — without overwriting the previous value
- Like seeds, this is a **workaround** — ideally you'd solve this at the source. But if you don't control the source, snapshots work well

> 📄 [Snapshots](https://docs.getdbt.com/docs/build/snapshots)

### `tests/`
- A place for **singular tests** written as SQL assertions
- The logic is simple: **if the query returns more than zero rows, the dbt build fails**
- Example from the course: a client needed to ensure that vehicle timestamps always covered exactly 24 hours per day. A test query checked for any day where the total hours deviated from 24 — catching logic errors like accidental filters or bad joins early
- This is one of several ways to test in dbt, but singular tests are especially good for **custom business rules** that don't fit standard schema tests

> 📄 [Data tests (singular & generic)](https://docs.getdbt.com/docs/build/data-tests)

---

## The `models/` Subfolders

dbt suggests organizing models into three layers:

### `staging/`
- Contains two things:
  - **Source definitions** — telling dbt where your raw data lives in the database
  - **Staging models** — a **1:1 copy** of each source table with only **minimal cleaning** applied
- Minimal cleaning means things like:
  - Fixing data types
  - Renaming columns
  - Filtering out clearly empty rows
  - Removing unnecessary columns
  - Standardizing values
- Keep it **1:1** — same number of rows and columns as the raw source. Breaking this rule is occasionally convenient but should be the exception

### `intermediate/`
- Everything that is **not raw** and **not ready to expose** to end users
- A catch-all for:
  - Complex joins
  - Heavy-duty cleaning or standardization
  - Data quality processing
- No strict guidelines on what goes here — if it doesn't fit neatly into staging or marts, it belongs in intermediate

### `marts/`
- Where all the **final, consumption-ready** tables live
- If it's in marts, it's **ready for end users**
- In a well-governed dbt project, **only marts tables should be exposed** to BI tools, analysts, and business stakeholders — nothing else
- Typically contains:
  - Tables ready for dashboards
  - Properly modeled, clean tables
  - Often star schemas, but not necessarily

---

**AND AFTER YOUR INITIATION ALL YOUR FILESYTEM WILL AUTOMATICALLY BE CREATED**

# Final-Work Done in Project:

## STAGING FOLDER 

**I am skipping the step of feeding data into GCP**

**Step 1**: Define Your Sources
dbt needs to know where your raw Kestra data lives.

1. Ensure you have a folder path: taxi_rides_ny/models/staging/

2. Inside staging, you should have a file named **schema.yml** with this exact code (using your BigQuery dataset name):

```YAML

version: 2

sources:
  - name: staging_core
    database: de-zoomcamp-2-485306
    schema: kestra_learning_dataset
    tables: 
      - name: 'green_tripdata'
      - name: 'yellow_tripdata'
```

Step 2: Create the Macro (The Translator)
This translates the raw payment numbers into readable text.
-   This is kind of a function with variables that we define like in programming languages.

1. Ensure you have a file at: taxi_rides_ny/macros/get_payment_type_description.sql

2. It must contain this Jinja code:

```Django
{# This macro returns the description of the payment_type #}
{% macro get_payment_type_description(payment_type_cd) -%}

    case cast({{ payment_type_cd }} as integer)
        when 1 then 'Credit card'
        when 2 then 'Cash'
        when 3 then 'No charge'
        when 4 then 'Dispute'
        when 5 then 'Unknown'
        when 6 then 'Voided trip'
        else 'EMPTY'
    end

{%- endmacro %}
```
**Step 3**: Save Your Staging Models
These are the SQL files that do the actual casting and cleaning, using the macro and sources defined above.



### stg_yellow_tripdata.sql
<details>
<summary>SQL QUERY FOR YELLOW_TRIPDATA</summary>

    ```SQL

    {{ config(materialized='view') }}

    select
        -- identifiers
        cast(vendorid as integer) as vendorid,
        cast(ratecodeid as integer) as ratecodeid,
        cast(pulocationid as integer) as pickup_locationid,
        cast(dolocationid as integer) as dropoff_locationid,
        
        -- timestamps
        cast(tpep_pickup_datetime as timestamp) as pickup_datetime,
        cast(tpep_dropoff_datetime as timestamp) as dropoff_datetime,
        
        -- trip info
        store_and_fwd_flag,
        cast(passenger_count as integer) as passenger_count,
        cast(trip_distance as numeric) as trip_distance,
        
        -- payment info
        cast(fare_amount as numeric) as fare_amount,
        cast(extra as numeric) as extra,
        cast(mta_tax as numeric) as mta_tax,
        cast(tip_amount as numeric) as tip_amount,
        cast(tolls_amount as numeric) as tolls_amount,
        cast(improvement_surcharge as numeric) as improvement_surcharge,
        cast(total_amount as numeric) as total_amount,
        cast(payment_type as integer) as payment_type,
        {{ get_payment_type_description(payment_type) }} as payment_type_description

    from {{ source('staging_core', 'yellow_tripdata') }}
    where vendorid IS NOT NULL

    {% if var('is_test_run', default=true) %}
    limit 100
    {% endif %}


    ```
</details>


### stg_green_tripdata.sql
<details>
<summary>SQL QUERY FOR GREEN_TRIPDATA</summary>
    ```SQL

    {{ config(materialized='view') }}

    select
        -- identifiers
        cast(vendorid as integer) as vendorid,
        cast(ratecodeid as integer) as ratecodeid,
        cast(pulocationid as integer) as pickup_locationid,
        cast(dolocationid as integer) as dropoff_locationid,
        
        -- timestamps
        cast(lpep_pickup_datetime as timestamp) as pickup_datetime,
        cast(lpep_dropoff_datetime as timestamp) as dropoff_datetime,
        
        -- trip info
        store_and_fwd_flag,
        cast(passenger_count as integer) as passenger_count,
        cast(trip_distance as numeric) as trip_distance,
        cast(trip_type as integer) as trip_type,
        
        -- payment info
        cast(fare_amount as numeric) as fare_amount,
        cast(extra as numeric) as extra,
        cast(mta_tax as numeric) as mta_tax,
        cast(tip_amount as numeric) as tip_amount,
        cast(tolls_amount as numeric) as tolls_amount,
        cast(ehail_fee as numeric) as ehail_fee,
        cast(improvement_surcharge as numeric) as improvement_surcharge,
        cast(total_amount as numeric) as total_amount,
        cast(payment_type as integer) as payment_type,
        {{ get_payment_type_description(payment_type) }} as payment_type_description

    from {{ source('staging_core', 'green_tripdata') }}
    where vendorid is not null

    -- macro to define a variable 'is_test_run' which is by deafult true that is by-deafult allow you to process only 100 rows and to get all define it false explicitly
    {% if var('is_test_run', default=true) %}
        limit 100
    {% endif %}


    ```
</details>
  -- 

- **IF YOU WANT TO JUST PREVIEW FIRST 5 ROWS JUST HIT THE BELOW COMMAND**

```bash
dbt show --select stg_green_tripdata --vars '{is_test_run: false}'
```
  - The above line of code will by default temporarily enter the **limit 5** statement in your code for display purpose and --vars '{is_test_run: false}' will make the **dafault variable false** to deny the statement of **limit 100**

![](./mod-4.1/3.png)

**Step 4**: Execution (Running the Code)
Now that the files are in place, it is time to command dbt to build them in BigQuery.

Make sure your terminal is currently inside the taxi_rides_ny folder, and run this exact sequence of commands:

1. Build the seed (if you haven't yet):
```bash
dbt seed
```
2. Build the staging views (The 100-row test run):
```bash
dbt run --select stg_yellow_tripdata stg_green_tripdata
```

![CREATION OF DATASET AND UPLOADING STAGING_DATA IN GCP](./mod-4.1/2.png)



**&#9888; WHILE RUNNING dbt run... COMMAND I ENCOUNTERD AN ERROR AND THAT IS THE LOCATION OF RAW DATA IS SET TO BE "US" WHILE PERFORMING CONFIGURATING AFTER OUR "dbt init" COMMAND BUT IT WAS "asia-south1"**

  - So to uncounter this i run a command that open the hidden profiles.yml file and make us change the location
```bash
code ~/.dbt/profiles.yml
```

 **&#9432; Now we are done with Staging Area and moving towards we are going to build the final Data Marts**

**BEFORE THIS HIT A COMMAND**
```bash
wget https://raw.githubusercontent.com/DataTalksClub/data-engineering-zoomcamp/main/04-analytics-engineering/taxi_rides_ny/seeds/taxi_zone_lookup.csv -P seeds/
```
**THE PURPOSE OF THIS IS TO SOLVE A SIMPLE PROBLEM:**

<details>
<summary>CLICK: </summary>

- **The Problem: Numbers vs. Names:**
  - Take a look at your raw Green or Yellow taxi data in BigQuery. For the pickup and dropoff locations, you will see columns like pickup_locationid and dropoff_locationid.

  - The data in those columns are just numbers (e.g., 132, 264, 43).

  - If you connect a business dashboard to this data right now, your charts will say: "**Most popular destination: Location 132**". Nobody knows what that means! so You want it to say: "**Most popular destination: JFK Airport**".

-  **The Solution: The Lookup Table:** This is where those two unfamiliar files come in:

    - **taxi_zone_lookup.csv** (The Dictionary): This is a tiny, separate file provided by the Zoomcamp. It is literally just a cheat sheet that says:

    -  ID 132 = JFK Airport (Queens)

    - ID 264 = Central Park (Manhattan)

    -  **dim_zones.sql** (The Cleaner): This is the dbt code that takes that dictionary, formats it nicely, and saves it in BigQuery so your massive taxi tables can connect to it.
</details>


## Building CORE MODELS(Final Data Marts):
### What are Core Models?

Right now, your data is clean, but it is still split into separate Yellow and Green taxi tables, and all the locations are just numbers (like LocationID 132).

In this phase, we are going to build the final Data Marts that a Data Analyst or CEO would connect to their dashboard. We do this by creating two types of tables:

1.  Dimensions (dim_): Lookup tables containing descriptive attributes (like turning LocationID 132 into JFK Airport).

2.  Facts (fact_): The massive master tables containing the actual numerical business events (stacking Green and Yellow taxis together and joining them to the dimension tables).


**The Star Schema** in E-commerce
Imagine you are a Data Engineer at this e-commerce giant. The business wants to analyze their sales performance. To do this, you build a Star Schema.

<details>
<summary>CLICK to know more about DIMENSION and FACT TABLES</summary>

1. **The Fact Table** (The Verbs)
The core business event here is "A customer purchased a product." So, you create a table called Fact_Sales.

    - What it holds: Pure numbers and IDs. It contains the metrics (measurements) of the event.

    - Examples of columns: quantity_sold (e.g., 2), total_price (e.g., $45.00), discount_applied (e.g., $5.00).

    - Why it's a verb: It simply records the action: Sale happened, 2 items, $45 exchanged.

2. **The Dimension Tables** (The Nouns)
If a business user looks at Fact_Sales, they just see a bunch of numbers. They need context to make business decisions. Who bought it? When? You build dimension tables surrounding the fact table to provide this context:

    - **Dim_Customer (Who)**: Contains Customer Name, Age, City, and VIP Status.

    - **Dim_Product (What)**- : Contains Product Name, Category (e.g., Electronics), Brand, and Supplier.

    - **Dim_Date (When)**: Contains the Year, Month, Day of the Week, and a flag indicating if it was a Holiday (e.g., Black Friday).

    - **Dim_Platform (Where)**: Contains the medium of purchase (e.g., iOS App, Android App, Desktop Website).

- How they work together: When the CEO asks, "How many Electronics were sold to VIP customers in New York via the iOS app on Black Friday?", the database easily connects the central Fact_Sales table to the surrounding Dimension tables to filter and calculate that exact answer in seconds.

- Without dimension tables, the fact table is just a giant, continuous calculator tape of meaningless numbers. Here is a breakdown of exactly what extra capabilities the dimension tables provided and the mechanics of how they did it.

1. What was the "Extra Thing"?
The extra thing was the ability to filter, group, and analyze the raw numbers based on descriptive business rules.

    - If you only had the Fact_Sales table, the only question you could answer is: "What was our total revenue today?" (e.g., $10,000,000). That is nice to know, but it doesn't help the business make decisions.

    - By adding dimension tables, you unlock the ability to answer complex, highly specific questions:

    - Grouping: "What is the revenue broken down by City?" (Using Dim_Customer)

    - Filtering: "Show me the sales only for Black Friday." (Using Dim_Date)

    - Slicing: "Which Platform (iOS vs. Android) sells the most Electronics?" (Using Dim_Platform and Dim_Product)

2. How exactly was this done? (The Mechanics)
In a database, this is achieved through a concept called Keys and Joins.

    - To keep the database fast and efficient, the Fact_Sales table does not store the actual text "iPhone 15" or "New York" or "VIP Customer". Storing words millions of times takes up too much space and slows the computer down.

    - Instead, it stores **numbers** called IDs (Foreign Keys).

    - Here is how the process actually works under the hood when a user asks a question:

    - The Fact Table holds the IDs: A row in Fact_Sales might look like this:

    - Date_ID: 20231124, Product_ID: 994, Customer_ID: 102, Quantity: 1, Revenue: $1000.

    - The Dimension Tables hold the details: **Dim_Product** says: Product_ID: 994 is an "iPhone 15" in the "Electronics" category.

    - **Dim_Customer** says: Customer_ID: 102 is "Jane Doe" from "New York" with "VIP" status.

    - The Database "Joins" them together: When the CEO asks for "Electronics sales to VIPs in New York", the database system temporarily links (joins) the Fact_Sales table to the dimension tables using those IDs.

    - Filtering and Math: The system looks at Dim_Customer, finds all the IDs for VIPs in New York, looks at Dim_Product to find IDs for Electronics, and then jumps into the Fact_Sales table to grab only the rows that match those specific IDs. Finally, it adds up the $1000 revenue numbers.
</details>

----
Let's build them!

**Step 1: Create the Core Folder**
Inside VS Code, navigate to your taxi_rides_ny/models/ folder.
Create a brand new subfolder inside it called core.

**Step 2: Build the Dimension Table (dim_zones.sql)**
First, we need to turn that raw CSV seed you uploaded earlier into a proper dbt model.

1. Inside your new core folder, create a file named dim_zones.sql.
```SQL
{{ config(materialized='table') }}

SELECT locationid, borough, zone, replace(service_zone, 'Boro', 'Green') AS service_zone
FROM {{ ref('taxi_zone_lookup') }}
```
Code:[dimensional_table](taxi_rides_ny/models/core/dim_zones.sql)

<details><summary>Why we clean the Dictionary, not the Fact Table</summary>
If we put the replace() correction inside fact_trips.sql, BigQuery would have to calculate that text replacement millions of times every time the pipeline runs. That wastes computer processing power and costs your company money.

Instead, Data Engineers use this golden rule: Clean the dictionary first.
By putting the replace() function in dim_zones.sql, BigQuery only has to run the
</details>
----

**Step 3: Build the Fact Table (fact_trips.sql)**

This is the grand finale. This model will grab your staged Yellow data, grab your staged Green data, stack them on top of each other using a UNION ALL, and then join them to the dim_zones table so we finally know the names of the neighborhoods.

1. Inside your core folder, create a file named fact_trips.sql.
```SQL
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
```

Code: [fact_table](taxi_rides_ny/models/core/fact_trips.sql)

## The union problem — yellow and green aren't identical

When you try to union the two staging models, it fails. The error: *set operation can only be applied with expressions with the same number of columns*. Turns out green has **two extra columns** that yellow doesn't:

### `trip_type`
- Values are `1` or `2`
- `1` = street hail (you flag down the taxi)
- `2` = booked via phone or app
- Yellow taxis **don't have this column** because by law you can only get a yellow taxi by hailing it on the street — it's always type 1
- Fix: add `trip_type` to the yellow staging model and hard-code it as `1` (street hail)

### `ehail_fee` (e-hail fee)
- An extra fee that can apply when you request a taxi through an app
- In practice, most of this data is null — the feature isn't consistently implemented across vendors
- Yellow taxis by definition **never** have an e-hail fee
- Fix: add `ehail_fee` to the yellow staging model and hard-code it as `0`

![Union Error due to unidentical number of columns](./mod-4.1/4.png)

**fix by adding these lines in stg_yellow_tripdata**
```code
cast(0 as numeric) as ehail_fee
cast(1 as integer) as trip_type
```

**Step 4: The Build Command**

Save both of those files. You now have a complete end-to-end data pipeline defined in code.

To execute the whole thing, you don't even need to select individual files anymore. Just go to your terminal and run the command to build the entire project:

```bash
dbt build
```

&#127881;&#127881; Finally we got our DIMENTIONAL TABLE **dim_zones** ready to use by Data Analyst

![Dimensional Table](./mod-4.1/5.png)

&#128721; The dataset dataset that are materialized as **'view'** are represented as "dotted grid icon" and the the one as **'table'** are represented as "dark grid icon" in image of google cloud.


### How we are going to use this fact_table in real life?
Think of it like a factory that has just finished manufacturing a brand-new car and parked it in the lot. You have built the product, but nobody has driven it yet.
<details><summary>CLICK for more details</summary>

**WHERE it goes next: BI Tools**
- A Data Engineer's job is to build the fact_trips table. A Data Analyst's job is to plug a software tool directly into that table to make visuals.

- Instead of writing SQL in the Google Cloud Console, an analyst connects a Business Intelligence (BI) tool—like Google Looker Studio, Tableau, or PowerBI—straight to your dbt_core_lakshya dataset.

**HOW it is used: Dashboarding and Decisions**
- Because you already did the heavy lifting of joining the dictionary and stacking the Yellow and Green taxis together, the Data Analyst has a incredibly easy job. They drag and drop columns to answer massive business questions:

- The CEO wants to know which taxi fleet makes more money. The analyst drags service_type (Yellow/Green) and total_amount into a bar chart.

- The Mayor wants to know which neighborhood is the busiest. The analyst drags your newly cleaned pickup_zone (e.g., "JFK Airport") into a pie chart.

- The Dispatcher wants to see a heatmap of where trips end. They use your dropoff_zone column on a literal map of New York City.

If you hadn't built fact_trips, the analyst would have to write that massive, complicated UNION ALL and INNER JOIN query every single time they wanted to load a chart, which would make the dashboard incredibly slow and expensive to run.
</details>

## source() vs ref() — the key distinction

This is an important moment in the course. Up until now we've been using `{{ source() }}` to pull in raw data. But that's **only** for things declared in your sources YAML — i.e. raw tables that live outside of dbt.

If the input to your model is **another dbt model**, you use `{{ ref() }}` instead.

- `{{ source('name', 'table') }}` → raw data defined in your YAML
- `{{ ref('model_name') }}` → another dbt model

> 📄 [ref() — full reference](https://docs.getdbt.com/reference/dbt-jinja-functions/ref)

This distinction matters because `ref()` also does something useful under the hood: it automatically builds the **dependency graph**. dbt knows that if model B refs model A, then A has to run first. You never have to manage run order yourself.

---

&#128721; If you just want to see the final, translated SQL code that dbt generates (without sending anything to BigQuery), you can use the compile command.
```bash
dbt compile --select stg_green_tripdata
```

## dbt Testing
In the old days, engineers had to write massive, complex Python scripts to check for bad data. In dbt, testing is shockingly easy. You just write a few rules in a simple YAML text file. Behind the scenes, dbt translates those rules into SQL queries, runs them against your BigQuery tables, and yells at you if any rows break the rules.

 Let's write your first tests!

  -  **Step 1**: Create the YAML File
    Inside VS Code, navigate to your taxi_rides_ny/models/core/ folder (the same place your fact_trips.sql file lives).

  -  Create a brand new file in that folder and name it exactly this:
    schema.yml

  - **Step 2**: Write the Test Rules.
  - **Step 3**: Execute the Tests.
    ```bash
    dbt test
    ```

**Category 1:** Generic Tests (The Core Four)
These are dbt's built-in tests. You don't write SQL for these; you just declare them in your schema.yml file, and dbt does the heavy lifting. There are exactly four built-in generic tests.
<details><summary>CLICK for details</summary>

**1.not_null**

    What it does: Fails if there is a single blank/null value in a column.

    How to apply it: Use it on critical IDs or timestamps. We just applied this to your pickup_locationid.

**2.unique**

    What it does: Fails if there are any duplicate values in a column.

    How to apply it: Use this strictly for Primary Keys. We applied this to locationid in dim_zones because every neighborhood should only be listed once. (Note: We cannot apply this to fact_trips right now because a single taxi trip doesn't have a unique ID column yet!)

**3.accepted_values** (Perfect for your project)

    What it does: Fails if a column contains a value that isn't on your strict, pre-approved list.

    How to apply it: Let's look at the service_type column in your fact_trips table. It should only ever say 'Yellow' or 'Green'. If a bug happens and it says 'Red' or 'Purple', you want the pipeline to fail.

**4.relationships** (The most powerful test)

    What it does: This checks Referential Integrity. It guarantees that an ID in one table actually exists in another table.

    How to apply it: You can tell dbt: "Check every single pickup_locationid in my massive fact_trips table. If any of those IDs are missing from my dim_zones dictionary, sound the alarm!"
</details>

![generic_test](./mod-4.1/6.png)

__

**Category 2:** Singular Tests (Custom SQL)
Sometimes the "Core Four" aren't enough. What if you want to test a business logic rule, like "A taxi ride cannot have a negative fare amount" or "A ride cannot drop off before it picks up"?

<details><summary>Click : For these, you write Singular Tests.</summary>

- **What it does:** You write a specific SQL query designed to find failing rows. If the query returns any rows, the test fails.

- **How to apply it:** You don't use YAML for this. Instead, you create a new .sql file inside your taxi_rides_ny/tests/ folder.

```SQL
SELECT pickup_locationid, dropoff_locationid, fare_amount
FROM {{ ref('fact_trips') }}
WHERE fare_amount < 0
```



Code: [singular_test](taxi_rides_ny/tests/assert_positive_fare_amount.sql)

```bash
dbt build --select assert_positive_fare_amount
```

</details>

![singular test](./mod-4.1/7.png)
&#128721; From above image "The Failure" of test warns to filter out the rows with negative fare amount(which generally refers refunds) by adding one more condition in fact_trips.sql

![singular test](./mod-4.1/8.png)

<details><summary>Why unique works for dim_zones</summary>
Think of dim_zones as a dictionary. In a dictionary, the word "Apple" only gets one definition.
In your dim_zones table, locationid = 132 (JFK Airport) only appears on exactly one row. Because we are 100% sure it should never duplicate, we can confidently put a unique test on locationid. If it ever appears twice, we know our dictionary is broken.</details>

<details>
<summary>Why unique blows up on fact_trips</summary>
fact_trips is a log of millions of individual taxi rides. To use the unique test, you must have a column where every single row has a completely different value.

Let's look at the columns we currently have in fact_trips. Which one could we test?

pickup_locationid? No. Thousands of rides start at JFK (ID 132) every day. If we test this, dbt will instantly fail and say, "Error: I found duplicates!"

vendorid? No. There are only two vendors (1 or 2). Millions of duplicates.

pickup_datetime? No. In a city like New York, it is extremely common for five different people to get into five different cabs at the exact same second (e.g., 2026-03-19 08:00:00). Duplicates exist here too.
</details>
__

**Category 3:** Source Freshness

The Problem: Your tests prove your data is accurate, but what if Kestra silently breaks and stops loading new CSVs? Your dashboard will look perfectly fine, but it will be showing data from three days ago!
<details><summary>Click: The Solution:</summary> 

You tell dbt to look at the timestamps in your raw data before it runs.
How it works: In your schema.yml, under your sources, you define a SLA (Service Level Agreement). You say, "If yellow_tripdata hasn't received new rows in the last 24 hours, throw a warning. If it has been 48 hours, fail the pipeline completely."
```YAML
  sources:
    - name: staging_core
      freshness:
        warn_after: {count: 24, period: hour}
        error_after: {count: 48, period: hour}
```
</details>

__

**Category 4:** Unit Tests

The Problem: Standard data tests (like the ones we just wrote) test the data inside your database. But what if you want to test your logic before you ever run the pipeline on real data?
<details><summary>Click: The Solution:</summary> Unit testing (a brand new feature in dbt 1.8+).
How it works: You create mock, fake inputs. For example, you write a unit test that says: "If I feed my dim_zones.sql model a fake row where the zone is 'Boro', assert that the output will be 'Green'." It proves your SQL code does exactly what it is supposed to do, regardless of what is happening in BigQuery.

--

```YAML
unit_tests:
  - name: test_boro_replacement_logic
    description: "Tests that the word 'Boro' is correctly replaced with 'Green' in the service_zone column."
    model: dim_zones
    given: 
      - input: ref('taxi_zone_lookup')
        rows: 
          - {locationid: 1, borough: 'Queens', zone: 'Astoria', service_zone: 'Boro'}
    expect:
      rows: 
          - {locationid: 1, borough: 'Queens', zone: 'Astoria', service_zone: 'Green'}
```

Code: [unit_test](taxi_rides_ny/models/core/unit_test.yml)
</details>

![unit_test](./mod-4.1/9.png)
__

**Category 5:** Model Contracts

The Problem: Imagine you have a downstream Data Analyst who built a massive Looker Studio dashboard relying on the pickup_locationid column. One day, you accidentally change the SQL to pickup_id. The pipeline builds successfully, but the entire dashboard crashes because the column vanished.

<details><summary>Click: The Solution:</summary> Model Contracts act as a strict legal agreement.
How it works: You define the exact columns and data types in your YAML file and set contract: enforced: true. If your SQL code tries to build a table that doesn't perfectly match that exact structure, dbt will completely block the build. It guarantees you never accidentally break downstream dashboards.

**Step 1:** Add the Contract to YAML
To enforce a contract, you have to explicitly declare two things: the config block and the exact data_type for every column you want to guarantee. (Since you are on BigQuery, the types must be BigQuery specific, like int64 and string).

Open your models/core/schema.yml file and update your dim_zones section to look exactly like this:

```YAML
models:
  - name: dim_zones
    config:
      contract:
        enforced: true
    columns:
      - name: locationid
        data_type: int64
        tests: 
          - unique
          - not_null
          
      - name: borough
        data_type: string
        
      - name: zone
        data_type: string
        
      - name: service_zone
        data_type: string
```

Code: [Model_Contract](taxi_rides_ny/models/core/schema.yml)

**Step 2:** Test the Contract
```bash
dbt build --select dim_zones
```



**Step 3:** See the Protection in Action (Optional)

If you want to see exactly how this saves your company from a dashboard crash, try breaking it on purpose:

1. Go into your dim_zones.sql file.

2. Change borough to borough_name.

3. Run dbt build --select dim_zones again.

4. Watch dbt throw a massive error explicitly telling you: "Contract broken! Your SQL doesn't match the agreed-upon YAML!" (Just remember to change it back to borough afterward!).



</details>

![unit_test](./mod-4.1/10.png)


__


## dbt Packages
One of the things that makes dbt's community so strong is packages. A dbt package is basically a self-contained dbt project — it has its own macros, tests, models, sources — but instead of using it yourself, you distribute it so other people can drop it into their own projects. Think Python libraries, but for dbt. This video covers the most useful packages out there and how to actually install and use them. 



<details><summary>Click: Packages worth knowing about</summary>

### dbt-utils

The big one. Maintained by dbt Labs, so it's well-kept and safe to use. It bundles a ton of common SQL utilities as macros — things like generating surrogate keys, deduplicating, pivoting, safe division, extracting URL parameters. Stuff most of us have written ourselves at some point.

The real kicker is **cross-database compatibility**. dbt-utils macros compile down to the correct SQL dialect depending on your warehouse. So the same macro works on BigQuery, DuckDB, Snowflake, etc. — no need to maintain separate versions of your code.

### dbt-codegen

A massive time-saver for the YAML grind. Codegen does two things:

- **YAML from SQL** — point it at a model or source and it auto-generates the `schema.yml` with all the columns listed out. No more manually typing hundreds of column names.
- **SQL from YAML** — the reverse. Give it a YAML spec and it generates a staging model SQL file following dbt conventions (single CTE for renaming, proper file naming, etc.).

### dbt-project-evaluator

Scores your dbt project against best practices. Good for teams that want a quick sanity check on whether they're following conventions.

### dbt-audit-helper

Handy when you're refactoring. It compares an old model against a new one and validates that they produce the same results — same columns, same row counts, same values. Takes the anxiety out of rewriting existing SQL.

### dbt-expectations

This is the one that makes custom tests almost unnecessary. It's a massive library of pre-built generic tests covering almost every assertion you can think of — row counts, value ranges, consistent casing, regex matching, approximate equality, and way more. In practice, if you need to test something, there's a very good chance dbt-expectations already has it.

> 📄 [dbt-expectations on the Package Hub](https://hub.getdbt.com/calogica/dbt_expectations/latest/)

### Warehouse-specific packages

The hub has plenty of packages tailored to specific platforms — Snowflake, BigQuery, etc. These typically come with models or macros for monitoring spend, evaluating best practices, applying constraints, or working with platform-specific features like semantic views.

---

## A note on trust

Packages on the dbt Hub have gone through a vetting process by dbt Labs — they're generally safe to use. Packages you find floating around on GitHub that aren't on the Hub? Take a closer look at what they actually do before dropping them into your project.


---

## How to install a package — the demo

The video walks through installing dbt-utils and using it to generate surrogate keys. Here's the workflow:

### 1. Create packages.yml

At the root of your dbt project (same level as `dbt_project.yml`), create a file called `packages.yml`. Declare the package and pin the version.

```yaml
packages:
  - package: dbt-labs/dbt_utils
    version: 1.1.1
```

### 2. Run `dbt deps`

This downloads and installs the package. After it runs, two things appear:

- A `package-lock.yml` file — contains a hash of exactly what was installed. Commit this to version control so everyone on your team gets the same versions.
- A `dbt_packages/` directory — this is where the installed package code lives. It's git-ignored by default (you don't want to commit other people's source code into your repo), but you can browse it if you're curious how the macros work.

### 3. Use it

Once installed, the package's macros are immediately available. You call them with the standard Jinja syntax, prefixing with the package name.

**Before (manual surrogate key):**
```sql
select
    -- Manual concatenation approach
    concat(
        cast(vendorid as string), '-',
        cast(lpep_pickup_datetime as string)
    ) as tripid,
    vendorid,
    pickup_datetime
from {{ source('staging', 'green_tripdata') }}
```

**After (using dbt_utils.generate_surrogate_key):**
```sql
select
    -- Clean, cross-database macro
    {{ dbt_utils.generate_surrogate_key(['vendorid', 'lpep_pickup_datetime']) }} as tripid,
    vendorid,
    pickup_datetime
from {{ source('staging', 'green_tripdata') }}
```

That's it. The macro handles the rest — compiles to the right SQL for whatever warehouse you're targeting (MD5 hash for BigQuery, hash function for Snowflake, etc.).

> 📄 [dbt deps command — docs](https://docs.getdbt.com/reference/commands/deps)
</details>
__
## Where documentation lives — YAML files

You've already seen YAML files in the context of sources. But they do more than just declare where raw data lives — they're also the **primary place to document your entire project**.

The most common convention is to have a single file called `schema.yml` per directory. Some teams prefer **one YAML file per model** — that's fine too, it keeps things from getting unwieldy when projects get large. For this course we stick with `schema.yml`.

> 📄 [Model properties — full reference](https://docs.getdbt.com/reference/model-properties)

---


## What you can document
<details><summary>Click for details</summary>

Almost everything in dbt can be documented. The structure is the same pattern regardless of what you're documenting:

### Sources

You already have a `sources.yml` — you can add descriptions to the source itself and to each table inside it.

```yaml
version: 2

sources:
  - name: staging
    description: >
      Raw NYC taxi trip data loaded from BigQuery external tables.
      Contains both yellow and green taxi trip records for 2019-2020.
    database: production
    schema: trips_data_all
    
    tables:
      - name: green_tripdata
        description: >
          Green taxi trip records. Green taxis operate primarily in
          outer boroughs (outside Manhattan).
          
      - name: yellow_tripdata
        description: Yellow taxi trips, primarily from Manhattan
```

### Models

In `schema.yml`, you switch from `sources:` to `models:`. Same idea — give each model a name and a description, then drill down into columns.

```yaml
version: 2

models:
  - name: dim_zones
    description: >
      Zone lookup table containing LocationID, borough, zone name and service zone.
      One row per taxi zone in NYC.
    columns:
      - name: locationid
        description: Primary key for taxi zones
        tests:
          - unique
          - not_null
      
      - name: borough
        description: NYC borough name (Manhattan, Queens, Brooklyn, Bronx, Staten Island, EWR)
      
      - name: zone
        description: Taxi zone name/neighborhood
      
      - name: service_zone
        description: Service zone type (Yellow, Green, or Airports)
```

### Columns
Under each model, you can list every column with:
- **name** — must match the actual column name
- **description** — what it means
- **data_type** — what type it should be (informational, not enforced)
- **tests** — we'll cover these in the next video, but the slot is here
- **meta** — custom key-value tags (more on this below)

### Macros and seeds
You can document these too, using the same YAML pattern. Same `version: 2` header, just different top-level keys.

---
</details>

## Multi-line descriptions

If you need more than one line for a description, use the YAML **pipe operator** (`|`) or **greater-than operator** (`>`). Everything indented under it becomes part of the description. The `>` folds newlines into spaces, while `|` preserves them.

```yaml
version: 2

models:
  - name: fct_trips
    description: |
      Fact table containing all taxi trips from both yellow and green taxis.
      
      This is the core analytical table for trip-level analysis.
      Each row represents a single trip with:
      - Trip identifiers and service type
      - Pickup and dropoff locations and timestamps
      - Trip details (distance, passenger count, etc.)
      - Payment information and amounts
      
      Data is filtered for 2019-2020 only and excludes records
      with unknown pickup or dropoff locations.
```

---

<details><summary>Click: Descriptions are not the only factor!</summary> 

One of the greatest things about dbt is that it does about 80% of the documentation work completely automatically. Even if you never wrote a single description, your dbt website would still show:

- The DAG (Lineage): dbt automatically reads your {{ ref() }} and {{ source() }} tags to draw the visual map of how tables connect.

- Your Tests: It automatically lists that trip_id is tested for uniqueness and that service_type only accepts Green/Yellow.

- Your Code: It automatically attaches the exact SQL you wrote to each model page so analysts can verify your logic.

- Column Types: It pulls in the int64 and string types we locked down with your Model Contracts.

The description: tags simply provide the human context. dbt knows how the table was built, but the description tells a human why it was built.

</details>
__

## Meta tags — custom metadata

The `meta` field lets you attach arbitrary key-value pairs to any column or model. There's no predefined set — you and your team decide what matters. Common examples:

- **PII** — flag columns that contain personally identifiable information
- **owner** — who's responsible for this data asset, who to contact if something breaks
- **importance** — mark which columns or models are critical vs. informational

These don't affect how dbt runs anything. They're purely for governance, discoverability, and helping your team navigate the project.

---

## Generating and viewing the docs

Two commands, run them in order:

```bash
dbt docs generate
```
- Compiles everything — your YAML descriptions, your model code, and metadata from the warehouse (like actual column types and table sizes) — into a JSON file
- In **dbt Cloud**, this happens automatically. There's even a checkbox for it
- In **dbt Core**, you have to run it yourself

```bash 
dbt docs serve
```
- Takes the generated JSON and spins up a local website (defaults to `localhost:8080`)
- Only needed if you're on **dbt Core** — dbt Cloud hosts the docs for you
- If you want other people to see it, you'll need to host it somewhere (S3, Netlify, etc.)

![dbt documentation](./mod-4.1/11.1.png)

### What the docs site shows you
- **Model code** — both the Jinja version you wrote and the compiled SQL that actually hits the database
- **Column info** — types, descriptions, anything you added
- **Lineage graph** — a visual DAG showing sources in green, all the way through to your final mart models. You can see exactly what depends on what, and whether a change might break something downstream
- **Project structure** — toggle between a folder view and a database view

It's more of a **technical documentation** tool than a pretty data catalog. It's not going to replace something like Looker or Confluent's data catalog for non-technical stakeholders. But for the people building the models, it's genuinely useful — you can see at a glance what data assets exist, how they connect, and how they work.

![dbt documentation](./mod-4.1/12.png)

<details><summary> 
Click: &#9888; WSL ISSUE</summary>


While hosting this on web I was facing an issue as I was working on WSL

1.  The Terminal Error (gio: Operation not supported)
When you run dbt docs serve, dbt does two things:

    - It starts a local web server.

    - It tries to automatically pop open your default web browser.
    Because you are likely running this inside WSL (Windows Subsystem for Linux), Linux tries to open a browser using a Linux command (gio), but it realizes it doesn't have a graphical screen attached to it. It throws that error because it can't "click" the link. This is completely harmless. The web server is still successfully running in the background.

2. The Blank Browser Screen
Even though the server is running, your Windows browser is staring at a blank screen on 127.0.0.1:8080.

    -  This happens because WSL creates its own little private network. Sometimes, Windows gets confused and cannot see the localhost running inside that Linux environment, or port 8080 is quietly being blocked by something else on your machine.

    **The Fix: Force it to be visible**
    We need to tell dbt to broadcast the website to all network interfaces so your Windows browser can easily see it, and let's change the port just in case 8080 is occupied.

    **Step 1:** Go to your terminal and press Ctrl + C to kill the current frozen server.

    **Step 2:** Run this modified command instead:
    ```bash
    dbt docs serve --host 0.0.0.0 --port 8081
    ```

    (The 0.0.0.0 tells Linux to open the doors to the host machine, and 8081 bypasses any traffic jams).

    **Step 3:** Open a new tab in your Edge browser and type in exactly this:
http://localhost:8081

</details>

## Data Visualization
We are going to take off our Data Engineer hard hats, put on our Data Analyst glasses, and actually see the millions of rows of data you just organized. We will use **Google Looker Studio** because it is completely free, runs in your browser, and has a native, instant connection to BigQuery.

<details><summary>Click: For Steps</summary>

**Step 1:** Start a Blank Dashboard
Open a new tab in your browser and go to: lookerstudio.google.com

- Make sure you are signed in with the exact same Google account you use for your Google Cloud/BigQuery project.

- Click the giant "+" (Blank Report) button in the top left corner to create a new canvas.

**Step 2:** Bridge the Connection to BigQuery
As soon as you open a blank report, Looker Studio will ask you where your data is coming from.

- Under the "Google Connectors" list, click on BigQuery. (It might ask you to authorize the connection—click allow).

- Choose My Projects.

- Select your Zoomcamp project: de-zoomcamp-2-485306.

- Select your newly minted dataset: dbt_core_lakshya.

- Select your master table: fact_trips.

- Click the blue Add button in the bottom right corner, and then click Add to Report.

**Step 3:** Build Your First Visual
Looker Studio will drop a boring, default table onto your white canvas. Let's delete that and build something that proves your pipeline actually worked!

- Click on that default table and press Delete on your keyboard.

- In the top toolbar, click Add a chart and select a Pie chart. Click anywhere on the blank canvas to drop it.

- Now, look at the Setup panel on the far right side of your screen. This is where you configure the data:

- Dimension: Drag and drop your service_type column into this box.

- Metric: Drag and drop Record Count (or trip_id set to Count) into this box.
</details>
__

The Reveal
If everything is connected perfectly, Looker Studio will send a query back to your BigQuery database, and you should instantly see a beautiful pie chart split perfectly between your Green and Yellow taxi fleets, showing exactly how many rides each fleet completed!

![data_visualization](./mod-4.1/13.png)

## Summary
![Sumamry](./mod-4.1/14.png)