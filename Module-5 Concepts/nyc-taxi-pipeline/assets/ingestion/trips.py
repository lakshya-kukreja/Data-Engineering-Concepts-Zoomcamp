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
  
  taxi_types = json.loads(vars_json).get("taxi_types", ["yellow", "green"])
  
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
        
        if taxi_type == 'yellow' and 'tpep_pickup_datetime' in df.columns:
          df.rename(columns={
              'tpep_pickup_datetime': 'pickup_datetime', 
              'tpep_dropoff_datetime': 'dropoff_datetime'
          }, inplace=True)
          print(f"trying to load {len(df)} rows for {taxi_type} for {month}.")

        elif taxi_type == 'green' and 'lpep_pickup_datetime' in df.columns:
          df.rename(columns={
              'lpep_pickup_datetime': 'pickup_datetime', 
              'lpep_dropoff_datetime': 'dropoff_datetime'
          }, inplace=True)
          print(f"trying to load {len(df)} rows for {taxi_type} for {month}.")

        
        dataframes.append(df)
        
        print(f"Successfully loaded {len(df)} rows for {taxi_type} for {month}.")
        
      except Exception as e:
        print(f"Warning: Failed to fetch data for {taxi_type} in {month}: Error: {e}")
        
  if not dataframes:
    print("No Data is found for given range")
    return pd.DataFrame() #this will create empty dataset that prevents the script or ingestion pipeline from termination with error.
  
  
  final_dataframe = pd.concat(dataframes, ignore_index=True).head(10000)
        
  return final_dataframe