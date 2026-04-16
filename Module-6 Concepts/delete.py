import pandas as pd
import time
import json
import os
from confluent_kafka import Producer
from dotenv import load_dotenv
import gcsfs

# 1. Load the environment variables
# This loads GOOGLE_APPLICATION_CREDENTIALS into the background
load_dotenv()

# Verify the key was loaded (Good for debugging, remove in production)
creds = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
'''
if not creds:
    print("❌ ERROR: GCP Credentials NOT found in environment!")
else:
    print(f"✅ Credentials loaded from: {creds}")
    if not os.path.exists(creds):
        print(f"❌ ERROR: The file path '{creds}' does not actually exist!")'''


fs = gcsfs.GCSFileSystem(token=os.getenv("GOOGLE_APPLICATION_CREDENTIALS"))

print("Fetching taxi data directly from GCP Bucket...")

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
gcs_path = "lk-kestra-fst-bkt/green_tripdata_2020_01.parquet"

'''# Fixed: pd.read_parquet instead of pd.read.parquet
df = pd.read_parquet(gcs_path, storage_options={"token": os.getenv("GOOGLE_APPLICATION_CREDENTIALS")})'''

try:
    # We open the file via gcsfs, and pass that to pandas
    with fs.open(gcs_path) as f:
        df = pd.read_parquet(f)
    print("✅ Data loaded successfully!")
except Exception as e:
    print(f"❌ Actual Error: {e}")

df_subset = df.head(100)
print("Starting to produce messages...")

# Fixed typos: row instead of rows, df_subset instead of df_sebset
for index, row in df_subset.iterrows():
    row_dict = row.to_dict()

    for col in ['lpep_pickup_datetime', 'lpep_dropoff_datetime']:
        if col in row_dict:
            row_dict[col] = str(row_dict[col])
        
    message_bytes = json.dumps(row_dict).encode('utf-8')

    # Fixed typo: delivery_report
    p.produce('green-trips', value=message_bytes, callback=delivery_report)
    time.sleep(0.5)

p.flush()
print("Finished sending data!")