## Raw Data Model

This project uses an immutable, append-only `raw_transactions` table as the single source of truth.
All reporting, analytics, and data science datasets are derived from this table via scheduled transformations.
