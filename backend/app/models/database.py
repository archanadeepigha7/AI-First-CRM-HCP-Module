import uuid
from sqlalchemy import Column, String, Text, Date, Time, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.core.db import Base
from datetime import datetime

class HCP(Base):
    __tablename__ = "hcp"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), unique=True, index=True, nullable=False)
    specialty = Column(String(100), nullable=False)
    hospital = Column(String(200), nullable=False)
    email = Column(String(100), nullable=True)
    phone = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    interactions = relationship("Interaction", back_populates="hcp", cascade="all, delete-orphan")
    followups = relationship("FollowUp", back_populates="hcp", cascade="all, delete-orphan")


class Interaction(Base):
    __tablename__ = "interactions"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    hcp_id = Column(String(36), ForeignKey("hcp.id"), nullable=False)
    interaction_type = Column(String(50), nullable=True)  # Meeting, Call, Email, Webinar
    date = Column(Date, nullable=True)
    time = Column(Time, nullable=True)
    attendees = Column(JSON, nullable=True)  # List of strings
    topics_discussed = Column(Text, nullable=True)
    materials_shared = Column(JSON, nullable=True)  # List of strings
    samples_distributed = Column(JSON, nullable=True)  # List of strings
    sentiment = Column(String(20), nullable=True)  # Positive, Neutral, Negative
    outcomes = Column(Text, nullable=True)
    followup_actions = Column(Text, nullable=True)
    summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    hcp = relationship("HCP", back_populates="interactions")
    followups = relationship("FollowUp", back_populates="interaction", cascade="all, delete-orphan")


class FollowUp(Base):
    __tablename__ = "followups"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    interaction_id = Column(String(36), ForeignKey("interactions.id"), nullable=True)
    hcp_id = Column(String(36), ForeignKey("hcp.id"), nullable=False)
    description = Column(Text, nullable=False)
    status = Column(String(50), default="Pending", nullable=False)  # Pending, Completed
    due_date = Column(Date, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    hcp = relationship("HCP", back_populates="followups")
    interaction = relationship("Interaction", back_populates="followups")
