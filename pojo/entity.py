"""Consultants Sessions ORM Entities (PostgreSQL).

user_key Twotablesat thesame time. Theisolation of thesessions is notdependent. JOIN, Delete/Clean up. user_key Thebulk is going.
"""
from sqlalchemy import BigInteger, Column, DateTime, Integer, String, Text

from config.DB import Base


class AdvisorSession(Base):
    __tablename__ = "ai_advisor_session"

    session_id = Column(String(32), primary_key=True)
    user_key = Column(String(64), nullable=False)
    title = Column(String(64), nullable=False, default="NewDialogue")
    message_count = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)


class AdvisorHistory(Base):
    __tablename__ = "ai_advisor_history"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    session_id = Column(String(32), nullable=False)
    user_key = Column(String(64), nullable=False)
    role = Column(String(16), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False)
