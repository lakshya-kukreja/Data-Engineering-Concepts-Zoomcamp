# &#x1F451;ny-taxi-pipine using **Bruin**
______
## What is Bruin?

Bruin is an end-to-end data platform that combines ingestion, transformations, orchestration, data quality checks, metadata, and lineage into a single tool.

Instead of using five or six different tools configured separately, Bruin lets you have your code logic, configurations, dependencies, and quality checks all in the same place.

## The modern data stack

A typical data stack involves several components:

- Extract/ingest data from third-party sources or databases into a data warehouse or data lake
- Run transformations: clean data, create reports, push results to a warehouse, lake, or third-party application
- Orchestrate: tell different scripts and services when to run, how to run, and how to communicate with each other
- Data quality and governance: ensure accuracy, completeness, and consistency of data before delivering it to consumers

Bruin brings all of these together so you don't need to be a DevOps person, data infrastructure engineer, and data architect just to build a pipeline.

## The Anatomy of a Bruin Project
A Bruin project relies on a strict directory and configuration structure.

- **.bruin.yml:** The environment and connection manager. This holds your database credentials (DuckDB paths, GCP service accounts). 

  &#9888; Crucial: Never commit this to GitHub.

- **pipeline.yml:** The orchestration file. It defines pipeline-level variables, default schedules, and global metadata.

- **assets/:** The actual pipeline logic. These are your SQL and Python files that define what happens to the data.


### In the industry, we follow what is called the Medallion Architecture:

- **Bronze (Raw):** Your ingestion.trips (messy, exact copy of the source).

- **Silver (Staging):** Your staging.stg_yellow_trips (cleaned, filtered, and joined with your payment_lookup seed).

- **Gold (Marts):** This is the final step. Dashboards don't want to query 3 million rows of individual taxi rides; it is too slow and expensive. They want aggregated, business-ready metrics.

## Let's Start Our Project:
### Sub-Segments of Project:
1. Pre-Setup.
2. Initializing nyc-taxi-project.
3. Ingestion (Raw)
4. Staging
5. Reports / Marts

## 1. Pre-Setup:
**Step 1:** Install the Bruin CLI and VS Code Extension

1. Install the CLI: Open your terminal (use Git Bash or WSL if you are on Windows) and run the official installation script:
```Bash
curl -LsSf https://getbruin.com/install/cli | sh
```

<details><summary>Click: Command Explaination</summary>

  1. The Fetcher: curl
curl is a command-line tool used to download data from the internet.

    The -LsSf part is a cluster of flags (options) that tell curl exactly how to behave:

 -  -L (Location): If the website has moved the file and issues a redirect, curl will follow the redirect to the new location.

  -  -s (Silent): Hides the progress bar and normal output so it doesn't clutter your terminal screen.

  -  -S (Show Error): Even though it is running in "silent" mode, this forces curl to still print an error message if something goes entirely wrong.

  -  -f (Fail): If the server returns an error (like a 404 Not Found), curl will fail silently instead of downloading an HTML error page and trying to pass it on.

  2. The Source: https://astral.sh/uv/install.sh
This is the direct web address of the shell script (a text file containing setup instructions) that curl is downloading.

  3. The Connector: | (Pipe)
The pipe character takes the output of the command on the left (the downloaded text of the install script) and immediately feeds it as input into the command on the right.

  4. The Executor: sh
sh stands for "shell." It takes the script that was just downloaded and executes the code on your computer, which handles the actual installation of the uv software.

</details>

### Bruin MCP

Bruin provides an MCP (Model Context Protocol) server that you can add to your IDE (Cursor, VS Code) to use AI agents for creating pipelines. Add the Bruin MCP under your IDE settings > Tools and MCP.

#### Bruin MCP Integration for VS Code

 Create a new file `mcp.json` in your Repository Root:
In the root directory of your project (the same level as your `.git` folder or `package.json`), create a new file named `mcp.json`.

Add the Configuration:
Open the **mcp.json** file and paste the following JSON configuration into it:

```json
{
  "servers": {
    "bruin": {
      "type": "stdio",
      "command": "bruin",
      "args": [
        "mcp"
      ]
    }
  },
  "inputs": []
}
```
This configuration instructs VS Code to launch the **bruin mcp** command, establishing a standard input/output connection with the Bruin MCP server.

```
bruin mcp
```
```bash
bruin init default ny-taxi-pipeline
cd ny-taxi-pipeline
```

![bruin initialization](../img/1.png)

## 2. Initializing nyc-taxi-project

### Architecture

Three-layered pipeline using DuckDB as a locally hosted database:

1. Ingestion layer: extract data and store in raw format
2. Staging layer: pre-process, clean, transform, join with lookup tables
3. Reports layer: aggregate data and run calculations

All assets have dependencies that create the data lineage Bruin uses for orchestration.

### Project setup

Initialize from the zoomcamp template:

```bash
bruin init zoomcamp my-taxi-pipeline
cd my-taxi-pipeline
```

Project structure:

```text
zoomcamp/
├── .bruin.yml
├── README.md
└── pipeline/
    ├── pipeline.yml
    └── assets/
        ├── ingestion/
        │   ├── trips.py
        │   ├── requirements.txt
        │   ├── payment_lookup.asset.yml
        │   └── payment_lookup.csv
        ├── staging/
        │   └── trips.sql
        └── reports/
            └── trips_report.sql
```


## 3. Ingestion

### trips.py(ingestion_python_script)

```trip.py

"""@bruin
name: ingestion.trips
type: python
image: python:3.11
connection: data_warehouse     #this connection name must be same as in .bruin.yml file

materialization:
  type: table
  strategy: create+replace #earlier I wrote "appwend" here but replace made me avoid the duplication
  
columns:
  - name: pickup_datetime
    type: timestamp
    description: when the meter was engaged
    
  - name: dropoff_datetime
    type: timestamp
    description: when the meter was disengaged

@bruin"""

import os 
import json
import datetime as datetime
import pandas as pd

def materialize():
  # to feed the starting and ending date provided by the orchestrator
  start_date_str = os.environ.get("BRUIN_START_DATE")
  end_date_str = os.environ.get("BRUIN_END_DATE")
  
  vars_json = os.environ.get("BRUIN_VARS", "{}") # this "{}" is just a fallback to ensure that program won't get WASTED if the orchestrator doesn't provide any vars for this pipeline
  
  taxi_types = json.loads(vars_json).get("taxi_types", ["yellow"])
  
  start_date = pd.to_datetime(start_date_str)
  end_date = pd.to_datetime(end_date_str)
  
  months = pd.date_range(start_date.replace(day=1), end_date, freq='MS').strftime("%Y-%m").tolist()
  
  dataframes = []
  
  for taxi_type in taxi_types:
    for month in months:
      url = f"https://d37ci6vzurychx.cloudfront.net/trip-data/{taxi_type}_tripdata_{month}.parquet"
      print("Attempting to Fetch ", url)
      
      try:
        df = pd.read_parquet(url)  
        df['taxi_type'] = taxi_type
        
        dataframes.append(df)
        
        print(f"Successfully loaded {len(df)} rows for {taxi_type} for {month}.")
        
      except Exception as e:
        print(f"Warning: Failed to fetch data for {taxi_type} in {month}: Error: {e}")
        
  if not dataframes:
    print("No Data is found for given range")
    return pd.DataFrame()
  
  final_dataframe = pd.concat(dataframes, ignore_index=True)
        
  return final_dataframe

```
[ingestion_script](./assets/ingestion/trips.py)

<details><summary>Click: Code Explaination</summary>


**vars_json = os.environ.get("BRUIN_VARS", "{}")**

The Scenario With the Fallback (Safe Coding)

- By adding that "{}" at the end, you are giving your assistant a backup plan. You are telling them: "Check your pocket for the BRUIN_VARS sticky note. If your pocket is empty, don't panic. Just pretend I handed you a blank piece of paper ("{}")."

Why an empty bracket "{}" specifically?

- The very next line in your script is going to try to read that paper as a JSON dictionary (which is always formatted with curly brackets, like a dictionary of rules).

- If the code tries to read None (nothing) as a dictionary, it breaks.

- If the code reads "{}" (an empty dictionary), it essentially says: "Okay, the dictionary is blank. There are no special rules here. I will just use the standard default setting" (which, in your script, is set to download "yellow" taxis)


**taxi_types = json.loads(vars_json).get("taxi_types", ["yellow"])**

Part 1: The Translator json.loads(vars_json)
- What it does: loads stands for "load string." It takes raw text and translates it into a Python dictionary (a format Python can easily search through).

- The Analogy: Imagine vars_json is a piece of paper written in a foreign language. Python can't just read it directly. json.loads() is like putting on translation glasses.

  - If the paper says {"taxi_types": ["green"]}, it translates it into a usable dictionary.

  - If the paper is our blank backup ("{}"), it translates it into a safe, empty Python dictionary: {}.

Part 2: The Specific Request (With Another Safety Net) .get("taxi_types", ["yellow"])
Once Python has translated the dictionary, it needs to find out what taxis to download.

-  .get("taxi_types"): This tells Python, "Look inside the dictionary and find the instructions labeled 'taxi_types'."

- , ["yellow"]: This is another fallback. Just like before, you are providing a backup plan in case the instructions are missing.

Putting it all together: Three Possible Scenarios
Here is how this single line handles different situations perfectly:

Scenario A: The orchestrator specifically asks for Green taxis.

- vars_json equals '{"taxi_types": ["green"]}'.

- Python translates it and looks for "taxi_types".

- It finds ["green"]! It ignores the fallback.

- Result: taxi_types = ["green"]

Scenario B: The orchestrator asks for Green AND Yellow taxis.

- vars_json equals '{"taxi_types": ["green", "yellow"]}'.

- Python translates it and looks for "taxi_types".

- It finds the list!

- Result: taxi_types = ["green", "yellow"]

Scenario C: No instructions were given at all (The Blank Paper).

- vars_json equals "{}" (our safety net from the previous line).

- Python translates it into an empty dictionary.

- It looks for "taxi_types" but finds absolutely nothing.

- Instead of crashing, it uses the fallback.

- Result: taxi_types = ["yellow"]

**months = pd.date_range(start_date.replace(day=1), end_date, freq='MS').strftime("%Y-%m").tolist()**

1. start_date.replace(day=1)
What it does: It takes your starting date and forces the "day" part to be the 1st of the month.

- The Math: 2024-01-15 becomes 2024-01-01.

- Why we do it: The NYC Taxi dataset publishes files for the entire month. Even if your orchestrator asks for data starting on the 15th, you still have to download the "January" file to get it. Rolling it back to the 1st ensures January is included in our search.

2. pd.date_range(..., end_date, freq='MS')
What it does: This is the core Pandas engine. It generates a sequence of timestamps between your new start date and your end date.

- The Magic of freq='MS': This stands for Month Start. It tells Pandas: "Don't give me every single day. Just hop from the start of one month to the start of the next until you hit the end date."

- The Output: A specialized Pandas list of full timestamps:
[2024-01-01 00:00:00,  2024-02-01 00:00:00,  2024-03-01 00:00:00]

3. .strftime("%Y-%m")
What it does: strftime stands for String Format Time. It takes those big, clunky timestamps and trims them down into clean text strings based on the format code you provide.

- The Format: %Y means a 4-digit year. %m means a 2-digit month.

- The Output: The exact format the NYC Taxi website uses for its URLs:
["2024-01", "2024-02", "2024-03"]

4. .tolist()
What it does: Up until this exact moment, the data was trapped inside a special Pandas object called a DatetimeIndex. This final command pops the data out of Pandas and turns it into a standard, normal Python list.

- Why we do it: Standard Python lists are much easier to use in a simple for loop (which is exactly what the very next line of your script does: for month in months:).

</details>
__

In older data engineering tools, you had to write a Python file to get the data, a separate SQL file to create the table, and a separate YAML file to schedule it.

Bruin uses this @bruin block to keep "Config-in-Code." Because everything about how to fetch, structure, and save the data is in one single file, it is incredibly easy to read, share, and update without getting lost in 50 different configuration files.



### .bruin.yml
``` yml
default_environment: dev

environments:
  dev:
    connections:
      duckdb:
        - name: data_warehouse
          path: ./local-taxi-data.duckdb

  prod:
    connections:
      google_cloud_platform:
        - name: data_warehouse
          service_account_file: location_of_keys.json
          project_id: project_id
          dataset: dataset_name 
  ```
  - Create a dataset in bigquery and give it a name same name will replace "dataset_name"

### requirements.txt

```
pandas
requests
pyarrow
python-dateutil
```

finally ingest data by running this command
```bash
bruin run --environment dev --start-date 2024-01-01 --end-date 2024-01-31
```

we need to procide backfill dates as we haven't mention the default date in pipelines.yml or in trips.py script so by default from environment it will take the current date and for which data is not available

![ingestion in data_warehouse](../img/2.png)

___

```bas
uv pip install -r requirements.txt
```


_________


## MCP (Model-Context-Protocol)

### 1. What is the Model Context Protocol (MCP)?
<details><summary>CLICK: For Details</summary>
Think of MCP as the "USB-C cable" for Artificial Intelligence.

Historically, if you wanted an AI model to talk to GitHub, you had to write custom API code. If you wanted it to talk to Slack, more custom code. If you wanted it to query your local DuckDB database, even more custom code. This is called the "N x M" integration problem, and it's a nightmare for developers.

MCP solves this. Open-sourced by Anthropic, it is a universal, standardized protocol. **You write an "MCP Server" for your data source just once.** After that, any AI application that supports MCP (like Claude Desktop, Cursor IDE, etc.) can instantly plug into your data and understand how to use it.
</details>

### 2. The Architecture (How it Works)

MCP has three main moving parts:

- **The Host:** The application the user is interacting with (e.g., Claude Desktop, your custom chatbot).

- **The Client:** A protocol layer inside the Host that knows how to speak "MCP".

- **The Server:** A lightweight script (which you build) that securely connects to your local files, databases, or external APIs and exposes them to the Client.


The Server exposes capabilities to the AI using three "Primitives":

- Resources: Read-only data the AI can look at (like reading a local text file).

- Tools: Functions the AI can execute to take action (like querying a database or fetching a web page).

- Prompts: Pre-built templates to guide the AI's behavior.


### 3. How to Implement MCP in Python (A Real Example)

We will use FastMCP, which is part of the official Python SDK and makes building servers incredibly easy.

**Step 1:** Install the SDK
In your terminal (make sure your Python environment is active), install the MCP library:

```bash
uv pip install "mcp[cli]" duckdb
```

**Step 2:** Write the Server Code

```Python
from mcp.server.fastmcp import FastMCP
import duckdb

# 1. Initialize the Server
mcp = FastMCP("Taxi Data Server")

# 2. Define a Tool using a simple decorator
@mcp.tool()
def get_daily_revenue(trip_date: str) -> str:
    """
    Get the total taxi revenue for a specific date.
    Format date as YYYY-MM-DD.
    """
    try:
        # Connect to the DuckDB database 
        conn = duckdb.connect('local-taxi-data.duckdb', read_only=True)
        
        # Query the data
        query = f"""
            SELECT total_revenue 
            FROM reports.daily_revenue 
            WHERE trip_date = '{trip_date}'
        """
        result = conn.execute(query).fetchone()
        
        if result:
            return f"The total revenue for {trip_date} was ${result[0]}"
        return f"No revenue data found for {trip_date}."
        
    except Exception as e:
        return f"Database error: {str(e)}"

# 3. Run the Server
if __name__ == "__main__":
    mcp.run(transport="stdio")
```
[!taxi_server.py](/Module-5%20Concepts/nyc-taxi-pipeline/taxi_server.py)
<details><summary>Click: Code Explaination</summary>
___
</details>

### 4. How to Use Your New Server
Once you write that script, you have a fully functioning MCP server! Here is how you actually use it:

**Option A:** The MCP Inspector (For Testing)
You can test your server locally in a web browser without an AI model by using the official MCP Inspector. Run this in your terminal:

```Bash
npx @modelcontextprotocol/inspector uv run taxi_server.py
```
This opens a local webpage where you can manually click the "get_daily_revenue" tool, type in a date, and see your DuckDB data pop out.

![MCP Inspector](../img/7.png)



______


```Bash
terraform apply
```

