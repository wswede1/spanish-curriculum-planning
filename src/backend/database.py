"""Database models and connection for tracking student completions."""

from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()


class StudentSubmission(Base):
    """Tracks student submissions for activities."""

    __tablename__ = "student_submissions"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String, index=True, nullable=False)
    student_name = Column(String, nullable=False)
    lesson_number = Column(String, index=True, nullable=False)
    activity_name = Column(String, index=True, nullable=False)
    submission_data = Column(JSON, nullable=False)  # Stores answers
    completed = Column(Boolean, default=False)
    submitted_at = Column(DateTime, default=datetime.utcnow)
    is_heritage_speaker = Column(Boolean, default=False)


class AIFeedback(Base):
    """Stores AI-generated feedback for student responses."""

    __tablename__ = "ai_feedback"

    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, index=True, nullable=False)
    question_id = Column(String, nullable=False)
    student_response = Column(Text, nullable=False)
    feedback_text = Column(Text, nullable=False)
    feedback_data = Column(JSON, nullable=True)  # Structured feedback
    generated_at = Column(DateTime, default=datetime.utcnow)


class SchoologySync(Base):
    """Tracks synchronization with Schoology."""

    __tablename__ = "schoology_sync"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String, index=True, nullable=False)
    lesson_number = Column(String, index=True, nullable=False)
    schoology_assignment_id = Column(String, nullable=False)
    grade_synced = Column(Boolean, default=False)
    completion_grade = Column(Integer, nullable=True)  # 100 or 50
    synced_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)


# Database setup
def get_database_url():
    """Get database URL from environment or default to SQLite."""
    import os
    return os.getenv("DATABASE_URL", "sqlite:///./curriculum_tracking.db")


def init_db():
    """Initialize database and create tables."""
    engine = create_engine(
        get_database_url(), connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(bind=engine)
    return engine


def get_session():
    """Get database session."""
    engine = init_db()
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal()
