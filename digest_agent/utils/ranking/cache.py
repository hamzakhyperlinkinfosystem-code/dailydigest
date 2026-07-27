from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, Dict, Any

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import declarative_base, sessionmaker, Mapped, mapped_column

# --------------------------------------------------
# Database
# --------------------------------------------------

DATA_DIR = Path("data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DATA_DIR / "digest.db"

engine = create_engine(
    f"sqlite:///{DB_PATH}",
    future=True,
)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()


# --------------------------------------------------
# Cache Table
# --------------------------------------------------

class RankingCache(Base):
    __tablename__ = "ranking_cache"

    id: Mapped[int] = mapped_column(primary_key=True)

    content_hash: Mapped[str] = mapped_column(
        String,
        unique=True,
        nullable=False,
    )

    url: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    llm_score: Mapped[int] = mapped_column(
        Integer,
        default=0,
    )

    ranking_reason: Mapped[str] = mapped_column(
        Text,
        default="",
    )

    response_json: Mapped[str] = mapped_column(
        Text,
        default="{}",
    )

    ranked_at: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "content_hash",
            name="uq_content_hash",
        ),
    )


Base.metadata.create_all(bind=engine)


# --------------------------------------------------
# Hashing
# --------------------------------------------------

def generate_content_hash(item: Dict[str, Any]) -> str:
    """
    Generates a stable SHA256 hash for an item.

    If title/summary changes, the hash changes,
    forcing the item to be reranked.
    """

    text = "|".join(
        [
            item.get("title", "").strip(),
            item.get("summary", "").strip(),
            item.get("url", "").strip(),
        ]
    )

    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# --------------------------------------------------
# Lookup
# --------------------------------------------------

def get_cached_result(
    item: Dict[str, Any],
) -> Optional[Dict[str, Any]]:

    session = SessionLocal()

    try:

        content_hash = generate_content_hash(item)

        row = (
            session.query(RankingCache)
            .filter_by(content_hash=content_hash)
            .first()
        )

        if row is None:
            return None

        return {
            "llm_score": row.llm_score,
            "ranking_reason": row.ranking_reason,
            "response": json.loads(row.response_json),
            "ranked_at": row.ranked_at,
        }

    finally:
        session.close()


# --------------------------------------------------
# Exists
# --------------------------------------------------

def is_cached(item: Dict[str, Any]) -> bool:

    return get_cached_result(item) is not None


# --------------------------------------------------
# Save
# --------------------------------------------------

def save_cached_result(
    item: Dict[str, Any],
    llm_score: int,
    ranking_reason: str,
    response: Dict[str, Any],
):

    session = SessionLocal()

    try:

        content_hash = generate_content_hash(item)

        row = (
            session.query(RankingCache)
            .filter_by(content_hash=content_hash)
            .first()
        )

        if row:

            row.llm_score = llm_score
            row.ranking_reason = ranking_reason
            row.response_json = json.dumps(
                response,
                ensure_ascii=False,
            )
            row.ranked_at = datetime.now(
                timezone.utc
            ).isoformat()

        else:

            row = RankingCache(
                content_hash=content_hash,
                url=item.get("url", ""),
                llm_score=llm_score,
                ranking_reason=ranking_reason,
                response_json=json.dumps(
                    response,
                    ensure_ascii=False,
                ),
                ranked_at=datetime.now(
                    timezone.utc
                ).isoformat(),
            )

            session.add(row)

        session.commit()

    finally:
        session.close()


# --------------------------------------------------
# Delete
# --------------------------------------------------

def delete_cached_result(item: Dict[str, Any]):

    session = SessionLocal()

    try:

        content_hash = generate_content_hash(item)

        row = (
            session.query(RankingCache)
            .filter_by(content_hash=content_hash)
            .first()
        )

        if row:

            session.delete(row)
            session.commit()

    finally:
        session.close()


# --------------------------------------------------
# Clear Cache
# --------------------------------------------------

def clear_cache():

    session = SessionLocal()

    try:

        session.query(RankingCache).delete()
        session.commit()

    finally:
        session.close()