import os
import psycopg2
from ingestion.logger import get_logger

logger = get_logger(__name__)

MATERIALIZED_VIEWS = [
    "daily_transaction_metrics",
    "currency_transaction_metrics",
    "user_transaction_metrics",
    "user_transaction_features",
]


def get_connection():
    """
    Create a database connection.
    Password is fetched at runtime from environment variables.
    """
    return psycopg2.connect(
        dbname="transaction_pipeline",
        user="postgres",
        password=os.getenv("DB_PASSWORD"),
        host="localhost",
        port=5432,
    )


def refresh_materialized_views(cursor):
    """
    Refresh all analytics materialized views.
    """
    for view in MATERIALIZED_VIEWS:
        logger.info(f"Refreshing materialized view: {view}")
        cursor.execute(f"REFRESH MATERIALIZED VIEW {view};")


def run_refresh():
    """
    Main analytics refresh execution.
    """
    logger.info("Starting analytics refresh process")

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        refresh_materialized_views(cursor)

        conn.commit()
        logger.info("All materialized views refreshed successfully")

    except Exception as e:
        logger.error(f"Analytics refresh failed: {e}", exc_info=True)
        raise

    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()

        logger.info("Database connection closed")


if __name__ == "__main__":
    run_refresh()
