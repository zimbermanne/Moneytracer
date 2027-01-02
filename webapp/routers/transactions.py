import datetime
import hmac
import os
from collections import defaultdict
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models import IngestedTransaction, User

router = APIRouter(prefix="/api/transactions", tags=["transactions"])

_bearer_scheme = HTTPBearer(auto_error=False)


async def verify_ingest_auth(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> Optional[User]:
    """Authenticate via MOBILE_INGEST_API_KEY Bearer token or existing JWT user auth."""
    api_key = os.getenv("MOBILE_INGEST_API_KEY", "").strip()
    if credentials and credentials.scheme.lower() == "bearer" and api_key:
        if hmac.compare_digest(credentials.credentials, api_key):
            return None

    token = credentials.credentials if credentials else None
    return await get_current_user(request=request, token=token, db=db)


class TransactionIngestRequest(BaseModel):
    type: Literal["expense", "income"]
    amount: float = Field(..., gt=0)
    currency: str = Field(..., min_length=1, max_length=10)
    vendor: Optional[str] = Field(None, max_length=150)
    date: datetime.date
    category: Optional[str] = Field(None, max_length=80)
    business_tag: Optional[str] = Field(None, max_length=80)
    notes: Optional[str] = None
    source: str = Field("android_ocr", min_length=1, max_length=50)
    client_tx_id: Optional[str] = Field(None, max_length=100)

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, v: str) -> str:
        cleaned = v.strip().upper()
        if not cleaned:
            raise ValueError("currency must not be empty")
        return cleaned


class TransactionIngestResponse(BaseModel):
    id: int
    type: str
    amount: float
    currency: str
    vendor: Optional[str]
    date: datetime.date
    category: Optional[str]
    business_tag: Optional[str]
    notes: Optional[str]
    source: str
    client_tx_id: Optional[str]
    created_at: datetime.datetime
    idempotent_replay: bool = False


@router.post(
    "/ingest",
    response_model=TransactionIngestResponse,
    status_code=status.HTTP_201_CREATED,
)
def ingest_transaction(
    payload: TransactionIngestRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(verify_ingest_auth),
):
    if payload.client_tx_id:
        existing = (
            db.query(IngestedTransaction)
            .filter(IngestedTransaction.client_tx_id == payload.client_tx_id)
            .first()
        )
        if existing:
            return TransactionIngestResponse(
                id=existing.id,
                type=existing.type,
                amount=existing.amount,
                currency=existing.currency,
                vendor=existing.vendor,
                date=existing.date,
                category=existing.category,
                business_tag=existing.business_tag,
                notes=existing.notes,
                source=existing.source,
                client_tx_id=existing.client_tx_id,
                created_at=existing.created_at,
                idempotent_replay=True,
            )

    tx = IngestedTransaction(
        account_id=current_user.account_id if current_user else None,
        type=payload.type,
        amount=payload.amount,
        currency=payload.currency,
        vendor=payload.vendor,
        date=payload.date,
        category=payload.category,
        business_tag=payload.business_tag,
        notes=payload.notes,
        source=payload.source,
        client_tx_id=payload.client_tx_id,
    )
    db.add(tx)
    db.commit()
    db.refresh(tx)

    return TransactionIngestResponse(
        id=tx.id,
        type=tx.type,
        amount=tx.amount,
        currency=tx.currency,
        vendor=tx.vendor,
        date=tx.date,
        category=tx.category,
        business_tag=tx.business_tag,
        notes=tx.notes,
        source=tx.source,
        client_tx_id=tx.client_tx_id,
        created_at=tx.created_at,
        idempotent_replay=False,
    )


@router.get("/summary")
def get_transactions_summary(
    days: int = Query(90, ge=1, le=3650),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(verify_ingest_auth),
):
    cutoff = datetime.date.today() - datetime.timedelta(days=days)
    query = db.query(IngestedTransaction).filter(IngestedTransaction.date >= cutoff)
    if current_user and current_user.account_id is not None:
        query = query.filter(IngestedTransaction.account_id == current_user.account_id)

    rows = query.order_by(IngestedTransaction.date.desc(), IngestedTransaction.id.desc()).all()

    totals_by_category: dict[str, dict[str, float]] = defaultdict(lambda: {"expense": 0.0, "income": 0.0})
    totals_by_business_tag: dict[str, dict[str, float]] = defaultdict(lambda: {"expense": 0.0, "income": 0.0})

    for row in rows:
        cat_key = row.category or "Uncategorized"
        tag_key = row.business_tag or "Untagged"
        totals_by_category[cat_key][row.type] += row.amount
        totals_by_business_tag[tag_key][row.type] += row.amount

    recent_entries = [
        {
            "id": r.id,
            "type": r.type,
            "amount": r.amount,
            "currency": r.currency,
            "vendor": r.vendor,
            "date": r.date.isoformat(),
            "category": r.category,
            "business_tag": r.business_tag,
            "source": r.source,
        }
        for r in rows[:20]
    ]

    return {
        "days": days,
        "count": len(rows),
        "totals_by_category": dict(totals_by_category),
        "totals_by_business_tag": dict(totals_by_business_tag),
        "recent_entries": recent_entries,
    }
