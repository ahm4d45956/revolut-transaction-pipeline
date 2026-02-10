## Raw Data Model

This project uses an immutable, append-only `raw_transactions` table as the single source of truth.
All reporting, analytics, and data science datasets are derived from this table via scheduled transformations.


## Event Streaming

In production, transaction events would be streamed via Kafka.
For local development, this project simulates a Kafka topic using an append-only event log to preserve event-driven semantics without infrastructure overhead.
