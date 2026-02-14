import json
import os
import psycopg2
from pathlib import Path
from ingestion.logger import get_logger

logger = get_logger(__name__)

EVENT_LOG_PATH = Path("data/transactions.log")


def get_connection():
    """
    Create a new database connection.
    Password is fetched at runtime from environment variables.
    """
    return psycopg2.connect(
        dbname="transaction_pipeline",
        user="postgres",
        password=os.getenv("DB_PASSWORD"),
        host="localhost",
        port=5432,
    )


def validate_event(event: dict):
    """
    Validate required event fields.
    """
    required_fields = {
        "transaction_id",
        "user_id",
        "account_id",
        "transaction_type",
        "amount",
        "currency",
        "fee",
        "status",
        "event_timestamp",
    }

    missing = required_fields - event.keys()
    if missing:
        raise ValueError(f"Missing fields in event: {missing}")


def ingest_event(cursor, event: dict):
    """
    Insert event into raw_transactions table.
    Uses ON CONFLICT to ensure idempotency.
    """
    cursor.execute(
        """
        INSERT INTO raw_transactions (
            transaction_id,
            user_id,
            account_id,
            transaction_type,
            amount,
            currency,
            fee,
            status,
            event_timestamp,
            metadata
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (transaction_id) DO NOTHING;
        """,
        (
            event["transaction_id"],
            event["user_id"],
            event["account_id"],
            event["transaction_type"],
            event["amount"],
            event["currency"],
            event["fee"],
            event["status"],
            event["event_timestamp"],
            json.dumps(event.get("metadata")),
        ),
    )


def run_ingestion():
    """
    Main ingestion pipeline execution.
    """
    logger.info("Starting ingestion process")

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        with open(EVENT_LOG_PATH) as f:
            for line in f:
                event = json.loads(line)

                validate_event(event)
                ingest_event(cursor, event)

        conn.commit()
        logger.info("Ingestion completed successfully")

    except Exception as e:
        logger.error(f"Ingestion failed: {e}", exc_info=True)
        raise

    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()

        logger.info("Database connection closed")


if __name__ == "__main__":
    run_ingestion()
