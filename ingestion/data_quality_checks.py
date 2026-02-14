import psycopg2

DB_CONFIG = {
    "dbname": "transaction_pipeline",
    "user": "postgres",
    "password": "Spiderman45956",
    "host": "localhost",
    "port": 5432,
}


def run_checks():
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()

    print("Running data quality checks...\n")

    # 1️⃣ No negative amounts
    cursor.execute("SELECT COUNT(*) FROM raw_transactions WHERE amount < 0;")
    negative_amounts = cursor.fetchone()[0]
    assert negative_amounts == 0, "Found negative transaction amounts!"

    # 2️⃣ No NULL critical fields
    cursor.execute("""
        SELECT COUNT(*) FROM raw_transactions
        WHERE transaction_id IS NULL
        OR user_id IS NULL
        OR event_timestamp IS NULL;
    """)
    null_critical = cursor.fetchone()[0]
    assert null_critical == 0, "Found NULL critical fields!"

    # 3️⃣ Aggregation integrity check
    cursor.execute("""
        SELECT
            SUM(amount),
            (SELECT total_volume FROM daily_transaction_metrics LIMIT 1)
        FROM raw_transactions;
    """)
    raw_sum, metric_sum = cursor.fetchone()

    assert float(raw_sum) == float(metric_sum), "Aggregation mismatch!"

    # 4️⃣ FX ratio bounds
    cursor.execute("""
        SELECT COUNT(*) FROM user_transaction_features
        WHERE fx_transaction_ratio < 0 OR fx_transaction_ratio > 1;
    """)
    invalid_ratio = cursor.fetchone()[0]
    assert invalid_ratio == 0, "Invalid FX ratio detected!"

    print("All data quality checks passed successfully.")

    cursor.close()
    conn.close()


if __name__ == "__main__":
    run_checks()
