from google.cloud import pubsub_v1      # pip install google-cloud-pubsub
import glob                             # for searching for json file
import json
import os
import csv
import itertools
import sys

# Search the current directory for the JSON file (including the service account key) 
# to set the GOOGLE_APPLICATION_CREDENTIALS environment variable.
files = glob.glob("*.json")
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = files[0]

# Set the project_id and topic name
project_id = "YOUR_ID_HERE"
topic_name = "labelTopic"

# create a publisher and get the topic path for the publisher
publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(project_id, topic_name)
print(f"Publishing records to {topic_path}", flush=True)

# ID generator
id_counter = itertools.count(start=1)

# Open and read the CSV file
with open("Labels.csv", newline="", encoding="utf-8") as csvfile:
    reader = csv.DictReader(csvfile)

    # Iterate over each row in the CSV
    for row in reader:
        try:
            # Explicitly cast CSV strings to correct types
            record = {
                "ID": next(id_counter),
                "time": int(float(row["time"])),
                "profile_name": row["profileName"],
                "temperature": float(row["temperature"]) if row["temperature"] != "" else None,
                "humidity": float(row["humidity"]) if row["humidity"] != "" else None,
                "pressure": float(row["pressure"]) if row["pressure"] != "" else None
            }

            message = json.dumps(record).encode("utf-8")
            print(f"Producing record: {record}", flush=True)

            # Publish message
            future = publisher.publish(topic_path, message)

            # ensure that the publishing has been completed successfully
            future.result(timeout=10)

        except Exception as e:
            print(f"Skipping invalid row {row}: {e}", file=sys.stderr, flush=True)

print("All records have been published successfully.", flush=True)
