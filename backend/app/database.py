"""SQLAlchemy database configuration.

Production recommendation: PostgreSQL with pgvector extension.
Local fallback: SQLite file database (clearly surfaced via /api/health and Settings).
"""

from __future__ import annotations

from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import settings

connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    future=True,
    pool_pre_ping=True,
)

# Enable foreign keys and WAL mode on SQLite for reliable relational integrity
if settings.DATABASE_URL.startswith("sqlite"):

    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.close()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _run_safe_migrations():
    """Idempotently add newly introduced columns to preserve existing project data."""
    inspector = inspect(engine)
    migrations = [
        ("projects", "guide_outdated", "BOOLEAN DEFAULT 0"),
        ("requirements", "priority", "VARCHAR(12) DEFAULT 'medium'"),
        ("clarification_questions", "input_type", "VARCHAR(20) DEFAULT 'choice'"),
        ("clarification_questions", "updated_at", "DATETIME"),
    ]
    with engine.begin() as conn:
        existing_tables = set(inspector.get_table_names())
        for table, column, col_type in migrations:
            if table not in existing_tables:
                continue
            cols = {c["name"] for c in inspector.get_columns(table)}
            if column not in cols:
                # Adjust boolean default syntax for PostgreSQL
                ddl_type = col_type
                if settings.DATABASE_URL.startswith("postgresql"):
                    ddl_type = col_type.replace("BOOLEAN DEFAULT 0", "BOOLEAN DEFAULT FALSE").replace("DATETIME", "TIMESTAMPTZ")
                conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {ddl_type}"))


def init_db():
    """Create all tables if they do not exist and run safe additive migrations."""
    from app import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    _run_safe_migrations()
