"""
Database Configuration and Session Management

Uses SQLite with WAL mode for better concurrent access.
SQLAlchemy is used as ORM for future migration flexibility.
"""

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import StaticPool

from app.core.config import settings

# SQLite-specific configuration for better performance
# StaticPool is used for SQLite to handle threading correctly
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
    echo=settings.DEBUG,
)


@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    """
    Configure SQLite for optimal performance and reliability.
    
    - WAL mode: Allows concurrent reads and writes
    - foreign_keys: Enforce referential integrity
    - synchronous NORMAL: Balance between safety and speed
    - cache_size: Larger cache for better read performance
    - busy_timeout: Wait on locks instead of failing immediately
    """
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.execute("PRAGMA synchronous=NORMAL")
    cursor.execute("PRAGMA cache_size=-64000")  # 64MB cache
    cursor.execute("PRAGMA busy_timeout=5000")  # 5 second timeout
    cursor.close()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    Dependency for FastAPI routes.
    Yields a database session and ensures it's closed after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialize the database.
    Creates all tables defined in the models.
    """
    # Import all models here to ensure they're registered
    from app.models import user, client, invoice, upload, audit
    
    Base.metadata.create_all(bind=engine)
