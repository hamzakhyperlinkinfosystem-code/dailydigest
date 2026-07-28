from __future__ import annotations

from pathlib import Path
from typing import List, Dict, Any
import json

from sqlalchemy import create_engine, Integer, String, Text, UniqueConstraint, Float, select
from sqlalchemy.orm import declarative_base, sessionmaker, Mapped, mapped_column

DATA_DIR = Path("data")
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "digest.db"

engine = create_engine(f"sqlite:///{DB_PATH}", future=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
Base = declarative_base()


class Item(Base):
    __tablename__ = "items"

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[str] = mapped_column(String(255), nullable=False, default="unknown")
    title: Mapped[str] = mapped_column(Text, nullable=False)
    url: Mapped[str] = mapped_column(Text, nullable=False)
    summary: Mapped[str] = mapped_column(Text, default="")
    authors: Mapped[str] = mapped_column(Text, default="[]")
    tags: Mapped[str] = mapped_column(Text, default="[]")
    published: Mapped[str] = mapped_column(String(255), default="")
    language: Mapped[str] = mapped_column(String(255), default="")
    stars: Mapped[str] = mapped_column(String(255), default="")
    downloads: Mapped[str] = mapped_column(String(255), default="")
    likes: Mapped[str] = mapped_column(String(255), default="")
    heuristic_score: Mapped[float] = mapped_column(Float, default=0)
    llm_score: Mapped[float] = mapped_column(Float, default=0)
    ranked_reason: Mapped[str] = mapped_column(Text, default="")
    metadata_json: Mapped[str] = mapped_column(Text, default="{}")

    __table_args__ = (UniqueConstraint("source", "url", name="uq_source_url"),)


def init_db():
    Base.metadata.create_all(bind=engine)

init_db()


def _json(value: Any, default: Any = None) -> str:
    """
    Safely convert Python objects to JSON strings.
    """

    if value is None:
        value = default if default is not None else {}

    try:
        return json.dumps(
            value,
            ensure_ascii=False,
        )
    except Exception:
        return json.dumps(
            default if default is not None else {},
            ensure_ascii=False,
        )

class DigestRepository:
    def __init__(self):
        self.session = SessionLocal()

    def close(self):
        self.session.close()

    # ----------------------------------------------

    def save_or_update(self, item: dict):

        existing = self.session.scalar(
            select(Item).where(
                Item.source == item["source"],
                Item.url == item["url"],
            )
        )

        metadata = {
            k: v
            for k, v in item.items()
            if k
            not in {
                "source",
                "type",
                "title",
                "url",
                "summary",
                "authors",
                "tags",
                "published",
                "language",
                "stars",
                "downloads",
                "likes",
                "heuristic_score",
                "llm_score",
                "ranking_reason",
            }
        }

        if existing:

            existing.type = item.get("type", "")

            existing.title = item.get("title", "")

            existing.summary = item.get("summary", "")

            existing.authors = _json(
                item.get("authors", [])
            )

            existing.tags = _json(
                item.get("tags", [])
            )

            existing.published = item.get(
                "published",
                "",
            )

            existing.language = item.get(
                "language",
                "",
            )

            existing.stars = str(
                item.get("stars", "")
            )

            existing.downloads = str(
                item.get("downloads", "")
            )

            existing.likes = str(
                item.get("likes", "")
            )

            existing.heuristic_score = float(
                item.get(
                    "heuristic_score",
                    0,
                )
            )

            existing.llm_score = float(
                item.get(
                    "llm_score",
                    0,
                )
            )

            existing.ranked_reason = item.get(
                "ranking_reason",
                "",
            )

            existing.metadata_json = _json(metadata)

            return

        row = Item(

            source=item.get("source", ""),

            type=item.get("type", ""),

            title=item.get("title", ""),

            url=item.get("url", ""),

            summary=item.get("summary", ""),

            authors=_json(
                item.get("authors", [])
            ),

            tags=_json(
                item.get("tags", [])
            ),

            published=item.get(
                "published",
                "",
            ),

            language=item.get(
                "language",
                "",
            ),

            stars=str(
                item.get("stars", "")
            ),

            downloads=str(
                item.get("downloads", "")
            ),

            likes=str(
                item.get("likes", "")
            ),

            heuristic_score=float(
                item.get(
                    "heuristic_score",
                    0,
                )
            ),

            llm_score=float(
                item.get(
                    "llm_score",
                    0,
                )
            ),

            ranked_reason=item.get(
                "ranking_reason",
                "",
            ),

            metadata_json=_json(metadata),
        )

        self.session.add(row)

    # ----------------------------------------------

    def save_all(self, items: list[dict]):

        for item in items:
            self.save_or_update(item)

        self.session.commit()

    # ----------------------------------------------

    def get_all(self):

        return self.session.scalars(
            select(Item)
        ).all()

    # ----------------------------------------------

    def get_by_type(self, item_type: str):

        return self.session.scalars(
            select(Item).where(
                Item.type == item_type
            )
        ).all()

    # ----------------------------------------------

    def clear(self):

        self.session.query(Item).delete()

        self.session.commit()

def save_items(items: list[dict]):

    repo = DigestRepository()

    try:
        repo.save_all(items)

    finally:
        repo.close()


def load_items():

    repo = DigestRepository()

    try:
        return repo.get_all()

    finally:
        repo.close()


def clear_items():

    repo = DigestRepository()

    try:
        repo.clear()

    finally:
        repo.close()