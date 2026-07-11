from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

# Construct the SQLAlchemy engine directly using the PostgreSQL DATABASE_URL.
# No SQLite check_same_thread connect_args are needed since we are running purely on PostgreSQL.
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
