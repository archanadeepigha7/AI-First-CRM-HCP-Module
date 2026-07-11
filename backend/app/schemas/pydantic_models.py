import datetime
from pydantic import BaseModel
from typing import List, Optional, Literal

# HCP Schemas
class HCPBase(BaseModel):
    name: str
    specialty: str
    hospital: str
    email: Optional[str] = None
    phone: Optional[str] = None

class HCPCreate(HCPBase):
    pass

class HCPOut(HCPBase):
    id: str
    created_at: datetime.datetime

    class Config:
        from_attributes = True


# FollowUp Schemas
class FollowUpBase(BaseModel):
    description: str
    status: str = "Pending"
    due_date: Optional[datetime.date] = None

class FollowUpCreate(FollowUpBase):
    hcp_id: str
    interaction_id: Optional[str] = None

class FollowUpOut(FollowUpBase):
    id: str
    hcp_id: str
    interaction_id: Optional[str] = None
    created_at: datetime.datetime

    class Config:
        from_attributes = True


# Interaction Schemas
class InteractionBase(BaseModel):
    interaction_type: Optional[Literal["Meeting", "Call", "Email", "Webinar"]] = None
    date: Optional[datetime.date] = None
    time: Optional[datetime.time] = None
    attendees: Optional[List[str]] = None
    topics_discussed: Optional[str] = None
    materials_shared: Optional[List[str]] = None
    samples_distributed: Optional[List[str]] = None
    sentiment: Optional[Literal["Positive", "Neutral", "Negative"]] = None
    outcomes: Optional[str] = None
    followup_actions: Optional[str] = None

class InteractionCreate(InteractionBase):
    hcp_id: str
    summary: Optional[str] = None

class InteractionOut(InteractionBase):
    id: str
    hcp_id: str
    summary: Optional[str] = None
    created_at: datetime.datetime
    followups: List[FollowUpOut] = []

    class Config:
        from_attributes = True


# Entity Extraction JSON Schema (Validated against LLM Outputs)
class InteractionExtractSchema(BaseModel):
    hcp_name: Optional[str] = None
    interaction_type: Optional[Literal["Meeting", "Call", "Email", "Webinar"]] = None
    date: Optional[datetime.date] = None
    time: Optional[datetime.time] = None
    attendees: Optional[List[str]] = None
    topics_discussed: Optional[str] = None
    materials_shared: Optional[List[str]] = None
    samples_distributed: Optional[List[str]] = None
    sentiment: Optional[Literal["Positive", "Neutral", "Negative"]] = None
    outcomes: Optional[str] = None
    followup_actions: Optional[str] = None
