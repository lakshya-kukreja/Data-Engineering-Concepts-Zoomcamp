import pandas as pd
import time
import json
import os
import math # <--- ADD THIS
from confluent_kafka import Producer
from dotenv import load_dotenv

# 1. Load the environment variables
# This loads GOOGLE_APPLICATION_CREDENTIALS into the background
load_dotenv()

# Verify the key was loaded (Good for debugging, remove in production)
if not os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
    print("WARNING: GCP Credentials not found in .env!")

# 2. Producer Configuration (Fixed dictionary syntax from ',' to ':')
conf = {'bootstrap.servers': 'localhost:9092'}   # Door opening for the bootstrap servers
p = Producer(conf)

def delivery_report(err, msg):
    if err is not None:
        print(f"Failed to deliver message: {err}")
    else:
        print(f"Message delivered to {msg.topic()} [{msg.partition()}]")

print("Fetching taxi data directly from GCP Bucket...")

# 3. Read Data
# Notice we don't need storage_options anymore. Pandas and GCSFS 
# will automatically find the GOOGLE_APPLICATION_CREDENTIALS env variable.

for month in range(1, 13):
    gcs_path = f"gs://lk-kestra-fst-bkt/green_tripdata_2020-{month:02d}.csv"
    print(f"Fetching data for month {month:02d}...")
    
    try:
        # Read the specific month

        
        """df = pd.read_csv(gcs_path, storage_options={"token": os.getenv("GOOGLE_APPLICATION_CREDENTIALS")}, low_memory=False)"""
        #since it was taking too much time to load intially that's way its good to even read only 100 rows for testing
        
        #change the no. of rows as per your need

        df = pd.read_csv(
            gcs_path, 
            nrows=20000, 
            storage_options={"token": os.getenv("GOOGLE_APPLICATION_CREDENTIALS")}
        )


        # Take the subset for THIS month
        df_subset = df.head(20000)
        print(f"Dev mode enabled: Only processing {len(df_subset)} rows.")
        
        print("Starting to produce messages...")
        for index, row in df_subset.iterrows():
            row_dict = row.to_dict()

            # --- THE STRICT SANITIZATION BLOCK ---
            for key, value in row_dict.items():
                # Strictly check for float NaNs and convert to None (JSON null)
                if isinstance(value, float) and math.isnan(value):
                    row_dict[key] = None
                    
            for col in ['lpep_pickup_datetime', 'lpep_dropoff_datetime']:
                if col in row_dict:
                    row_dict[col] = str(row_dict[col])
                
            # allow_nan=False acts as our strict gatekeeper!
            message_bytes = json.dumps(row_dict, allow_nan=False).encode('utf-8')
            # -------------------------------------

            # This is done so your terminal prints the success messages in real-time!
            p.poll(0)

            p.produce('green-trips', value=message_bytes, callback=delivery_report)
            #time.sleep(0.05)

    except Exception as e:
        print(f"Could not find or read month {month:02d}: {e}")
        continue # Skip to the next month if one is missing

# 4. Final Wrap-up
p.flush()
print("Finished sending the whole year of data!")