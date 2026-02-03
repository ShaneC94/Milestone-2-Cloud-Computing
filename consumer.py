from google.cloud import pubsub_v1      # pip install google-cloud-pubsub
import glob                             # for searching for json file
import json
import os

# Search the current directory for the JSON file (including the service account key) 
# to set the GOOGLE_APPLICATION_CREDENTIALS environment variable.
files=glob.glob("*.json")
os.environ["GOOGLE_APPLICATION_CREDENTIALS"]=files[0];

# Set project, topic, and subscription
project_id="YOUR_ID_HERE";
topic_name = "labelTopic"
subscription_id = "labelTopic-sub"

# Create subscriber client
subscriber = pubsub_v1.SubscriberClient()
subscription_path = subscriber.subscription_path(project_id, subscription_id)

print(f"Listening for messages on {subscription_path}..\n")

# A callback function for handling received messages
def callback(message: pubsub_v1.subscriber.message.Message) -> None:
    # Deserialize bytes to JSON string
    message_data = message.data.decode("utf-8")

    # Convert JSON string to dictionary
    record = json.loads(message_data)

    print("Consumed record:")
    for key, value in record.items():
        print(f"  {key}: {value}")

    # Adds a 'line' for readability
    print("-" * 40)

    # Report To Google Pub/Sub the successful processed of the received messages
    message.ack()

with subscriber:
    streaming_pull_future = subscriber.subscribe(subscription_path, callback=callback)
    try:
        streaming_pull_future.result()
    except KeyboardInterrupt:
        streaming_pull_future.cancel()
