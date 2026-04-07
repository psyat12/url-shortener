"""
Database models for URL shortener.
Defines the schema for storing shortened URLs and their statistics.
"""
from sqlalchemy import Column, Integer, String, DateTime, func
from database import Base
from datetime import datetime


class URLMapping(Base):
    """
    Model for storing URL mappings.
    
    Attributes:
        id: Primary key
        short_code: Unique 6-character short code
        original_url: The full URL provided by user
        created_at: Timestamp of URL creation
        click_count: Number of times this URL has been accessed
    """
    __tablename__ = "url_mappings"

    id = Column(Integer, primary_key=True, index=True)
    short_code = Column(String(10), unique=True, index=True, nullable=False)
    original_url = Column(String(2048), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    click_count = Column(Integer, default=0, nullable=False)

    def __repr__(self):
        return f"<URLMapping(short_code={self.short_code}, clicks={self.click_count})>"
