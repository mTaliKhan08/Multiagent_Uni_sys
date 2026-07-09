import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from src.config import config

# Ensure directory for sqlite db exists if it's a local file
if config.DB_PATH.startswith('sqlite:///'):
    db_path = config.DB_PATH.replace('sqlite:///', '')
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

engine = create_engine(config.DB_PATH, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """Dependency to get the database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
