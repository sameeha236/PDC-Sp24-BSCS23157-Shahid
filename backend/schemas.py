"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class DocumentBase(BaseModel):
    title: str
    content: str


class DocumentCreate(DocumentBase):
    pass


class DocumentUpdate(BaseModel):
    """Used for document updates with version for optimistic locking"""
    content: str
    version: int  # Current version on client side


class DocumentResponse(DocumentBase):
    id: int
    owner_id: int
    version: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserBase(BaseModel):
    email: str


class UserCreate(UserBase):
    clerk_id: str


class UserResponse(UserBase):
    id: int
    clerk_id: str
    is_premium: bool
    created_at: datetime

    class Config:
        from_attributes = True


class WebhookPayload(BaseModel):
    """Clerk webhook payload"""
    type: str
    data: dict


class LLMRequest(BaseModel):
    """Request to LLM endpoint"""
    prompt: str
    document_id: int
