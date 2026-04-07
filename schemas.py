"""
Pydantic schemas for request/response validation.
Handles data validation and serialization for API endpoints.
"""
from pydantic import BaseModel, HttpUrl, field_validator
from datetime import datetime
from typing import Optional


class URLShortenRequest(BaseModel):
    """Schema for URL shortening request."""
    url: str

    @field_validator('url')
    @classmethod
    def validate_url(cls, v):
        """Validate that URL is properly formatted."""
        if not v.startswith(('http://', 'https://')):
            raise ValueError('URL must start with http:// or https://')
        if len(v) > 2048:
            raise ValueError('URL is too long (max 2048 characters)')
        return v


class URLShortenResponse(BaseModel):
    """Schema for URL shortening response."""
    short_code: str
    short_url: str
    original_url: str
    created_at: datetime

    class Config:
        from_attributes = True


class URLStatsResponse(BaseModel):
    """Schema for URL statistics response."""
    short_code: str
    original_url: str
    click_count: int
    created_at: datetime

    class Config:
        from_attributes = True
