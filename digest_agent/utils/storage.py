from __future__ import annotations

from pathlib import Path
from typing import List, Dict, Any
import json

from sqlalchemy import create_engine, Column, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import declarative_base, sessionmaker

DATA_DIR = Path("data")
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "digest.db"

engine = create_engine(f"sqlite:///{DB_PATH}", future=True)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True)
    source = Column(String, nullable=False)
    type = Column(String, nullable=False, default="unknown")
    title = Column(String, nullable=False)
    url = Column(String, nullable=False)
    summary = Column(Text, default="")
    authors = Column(Text, default="[]")
    published = Column(String, default="")
    language = Column(String, default="")
    stars = Column(String, default="")
    metadata_json = Column(Text, default="{}")

    __table_args__ = (UniqueConstraint("source", "url", name="uq_source_url"),)


def init_db():
    Base.metadata.create_all(bind=engine)


def _to_json(value: Any, default):
    try:
        return json.dumps(value if value is not None else default, ensure_ascii=False)
    except Exception:
        return json.dumps(default, ensure_ascii=False)


def save_items(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    init_db()
    session = SessionLocal()
    saved = []

    for item in items:
        exists = (
            session.query(Item)
            .filter_by(source=item.get("source"), url=item.get("url"))
            .first()
        )
        if exists:
            continue

        metadata = {
            k: v for k, v in item.items()
            if k not in {
                "source", "type", "title", "url", "summary",
                "authors", "published", "language", "stars"
            }
        }

        row = Item(
            source=item.get("source", "unknown"),
            type=item.get("type", "unknown"),
            title=item.get("title", ""),
            url=item.get("url", ""),
            summary=item.get("summary", ""),
            authors=_to_json(item.get("authors", []), []),
            published=item.get("published", ""),
            language=item.get("language", ""),
            stars=str(item.get("stars", "")),
            metadata_json=_to_json(metadata, {}),
        )

        session.add(row)
        session.commit()
        saved.append(item)

    session.close()
    return saved