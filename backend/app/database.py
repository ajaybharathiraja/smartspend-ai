import os
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

ROOT = Path(__file__).resolve().parents[2]
raw_url = os.getenv("DATABASE_URL", "").strip()
if raw_url:
    if raw_url.startswith("postgres://"):
        raw_url = raw_url.replace("postgres://", "postgresql+psycopg2://", 1)
    elif raw_url.startswith("postgresql://"):
        raw_url = raw_url.replace("postgresql://", "postgresql+psycopg2://", 1)
    DB_URL = raw_url
    engine = create_engine(DB_URL, pool_pre_ping=True)
else:
    (ROOT / "data").mkdir(exist_ok=True)
    DB_URL = f"sqlite:///{(ROOT / 'data' / 'smartspend.db').as_posix()}"
    engine = create_engine(DB_URL, connect_args={"check_same_thread": False}, pool_pre_ping=True)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
