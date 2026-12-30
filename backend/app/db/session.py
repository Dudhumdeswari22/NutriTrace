"""SQLAlchemy engine, session factory, and FastAPI DB dependency."""

from collections.abc import Generator

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings
from app.db.base import Base

settings = get_settings()

_connect_args = (
    {"check_same_thread": False}
    if settings.database_url.startswith("sqlite")
    else {}
)

engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    connect_args=_connect_args,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """Yield a scoped SQLAlchemy session and ensure it closes after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create tables (and pgvector extension when connected to PostgreSQL)."""
    # Import models so metadata is populated before create_all.
    import app.models  # noqa: F401

    if engine.dialect.name == "postgresql":
        with engine.begin() as conn:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.create_all(bind=engine)

    # Ensure new columns added to user_dietary_profiles exist on existing dev databases
    inspector = inspect(engine)
    if "user_dietary_profiles" in inspector.get_table_names():
        existing_cols = {c["name"] for c in inspector.get_columns("user_dietary_profiles")}
        missing_ddl = {
            "lactose_avoidance": "BOOLEAN NOT NULL DEFAULT 0",
            "no_dietary_preference": "BOOLEAN NOT NULL DEFAULT 0",
            "other_dietary_preference": "VARCHAR(255)",
            "ingredients_to_avoid": "TEXT",
            "allergies_intolerances": "TEXT",
            "other_health_observation": "VARCHAR(255)",
            "additional_notes": "TEXT",
        }
        with engine.begin() as conn:
            for col_name, col_def in missing_ddl.items():
                if col_name not in existing_cols:
                    conn.execute(
                        text(f"ALTER TABLE user_dietary_profiles ADD COLUMN {col_name} {col_def}")
                    )
