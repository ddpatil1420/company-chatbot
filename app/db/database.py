from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import DATABASE_URL


engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind=engine, autoflush=False)

Base = declarative_base()


def get_db():
    """Yields a database session to FastAPI routes and ensures closure after use."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
