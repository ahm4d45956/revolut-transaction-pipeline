from typing import TypedDict, Optional
from datetime import datetime


class TransactionEvent(TypedDict):
    transaction_id: str
    user_id: int
    account_id: int
    transaction_type: str  # deposit | withdraw | fx | fee
    amount: float
    currency: str
    fee: float
    status: str            # success | failed
    event_timestamp: str   # ISO format
    metadata: Optional[dict]
