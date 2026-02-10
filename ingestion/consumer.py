import json
import uuid
import time
from datetime import datetime

EVENT_LOG_PATH = "data/transactions.log"


def generate_transaction_event():
    return {
        "transaction_id": str(uuid.uuid4()),
        "user_id": 1,
        "account_id": 1,
        "transaction_type": "fx",
        "amount": 100.0,
        "currency": "GBP",
        "fee": 0.5,
        "status": "success",
        "event_timestamp": datetime.utcnow().isoformat(),
        "metadata": {
            "source": "local-producer"
        },
    }


def write_event(event):
    with open(EVENT_LOG_PATH, "a") as f:
        f.write(json.dumps(event) + "\n")


if __name__ == "__main__":
    while True:
        event = generate_transaction_event()
        write_event(event)
        print(f"Produced event: {event}")
        time.sleep(2)
