"""
Database configuration and session management for SarkariResultAI
Uses SQLite for MVP - easily upgradeable to PostgreSQL later
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import scoped_session, sessionmaker

# Determine database path
DB_FOLDER = 'data'
DB_PATH = os.path.join(DB_FOLDER, 'app.db')

# Ensure data directory exists
os.makedirs(DB_FOLDER, exist_ok=True)

# Create engine with SQLite
# check_same_thread=False allows SQLite to work with Flask's threading model
DATABASE_URL = f'sqlite:///{DB_PATH}'
engine = create_engine(
    DATABASE_URL,
    connect_args={'check_same_thread': False},
    echo=False  # Set to True for SQL query debugging
)

# Create declarative base for models
Base = declarative_base()

# Create scoped session factory
SessionLocal = scoped_session(sessionmaker(autocommit=False, autoflush=False, bind=engine))

def init_db():
    """
    Initialize the database - create all tables defined in models
    Safe to call multiple times (won't recreate existing tables)
    """
    # Import all models here to ensure they're registered with Base
    from src.models.job import Job
    
    Base.metadata.create_all(bind=engine)
    print(f"✓ Database initialized at {DB_PATH}")

def get_db():
    """
    Dependency function to get database session
    Usage in routes:
        db = get_db()
        try:
            # your code
            db.commit()
        except:
            db.rollback()
        finally:
            db.close()
    """
    return SessionLocal()
