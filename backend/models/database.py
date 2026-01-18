from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://tiktok:SecurePass2024!@db:5432/tiktok_monitor")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class MonitoredAccount(Base):
    __tablename__ = "monitored_accounts"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    display_name = Column(String)
    is_active = Column(Boolean, default=True)
    added_at = Column(DateTime, default=datetime.utcnow)
    last_check = Column(DateTime)
    is_live = Column(Boolean, default=False)

class LiveRecording(Base):
    __tablename__ = "live_recordings"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, index=True, nullable=False)
    room_id = Column(String)
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime)
    video_path = Column(String)
    chat_path = Column(String)
    duration_seconds = Column(Integer)
    message_count = Column(Integer, default=0)
    viewer_count_max = Column(Integer, default=0)
    metadata = Column(JSON)
    status = Column(String, default="recording")  # recording, completed, error

def init_db():
    Base.metadata.create_all(bind=engine)
