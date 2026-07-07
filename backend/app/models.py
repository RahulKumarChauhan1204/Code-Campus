import datetime
import uuid
from sqlalchemy import Column, String, DateTime, Text, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.db import Base

class Session(Base):
    __tablename__ = "sessions"

    session_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    last_active_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    submissions = relationship("Submission", back_populates="session", cascade="all, delete-orphan")

class Submission(Base):
    __tablename__ = "submissions"

    submission_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String, ForeignKey("sessions.session_id"), nullable=False)
    source_code = Column(Text, nullable=False)
    status = Column(String, nullable=False, default="COMPLETED") # COMPLETED, FAILED
    analyzed_at = Column(DateTime, default=datetime.datetime.utcnow)
    parse_error_details = Column(Text, nullable=True)

    session = relationship("Session", back_populates="submissions")
    issues = relationship("DiagnosticIssue", back_populates="submission", cascade="all, delete-orphan")

class DiagnosticIssue(Base):
    __tablename__ = "diagnostic_issues"

    issue_id = Column(Integer, primary_key=True, autoincrement=True)
    submission_id = Column(String, ForeignKey("submissions.submission_id"), nullable=False)
    rule_id = Column(String, nullable=False)
    line_number = Column(Integer, nullable=False)
    column_number = Column(Integer, nullable=False)
    severity = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    replacement_snippet = Column(Text, nullable=True)

    submission = relationship("Submission", back_populates="issues")
