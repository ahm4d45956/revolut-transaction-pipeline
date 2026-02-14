import psycopg2
import pytest

DB_CONFIG = {
    "dbname": "transaction_pipeline",
    "user": "postgres",
    "password": "Spiderman45956",
    "host": "localhost",
    "port": 5432,
}


@pytest.fixture(scope="module")
def db_connection():
    conn = psycopg2.connect(**DB_CONFIG)
    yield conn
    conn.close()


def test_no_negative_amounts(db_connection):
    cursor = db_connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM raw_transactions WHERE amount < 0;")
    result = cursor.fetchone()[0]
    assert result == 0


def test_no_null_critical_fields(db_connection):
    cursor = db_connection.cursor()
    cursor.execute("""
        SELECT COUNT(*) FROM raw_transactions
        WHERE transaction_id IS NULL
        OR user_id IS NULL
        OR event_timestamp IS NULL;
    """)
    result = cursor.fetchone()[0]
    assert result == 0


def test_daily_aggregation_matches_raw(db_connection):
    cursor = db_connection.cursor()
    cursor.execute("SELECT SUM(amount) FROM raw_transactions;")
    raw_sum = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(total_volume) FROM daily_transaction_metrics;")
    metric_sum = cursor.fetchone()[0]

    assert float(raw_sum) == float(metric_sum)


def test_fx_ratio_bounds(db_connection):
    cursor = db_connection.cursor()
    cursor.execute("""
        SELECT COUNT(*) FROM user_transaction_features
        WHERE fx_transaction_ratio < 0 OR fx_transaction_ratio > 1;
    """)
    result = cursor.fetchone()[0]
    assert result == 0
