"""
Utility functions for URL shortener.
Provides helper functions for short code generation and validation.
"""
import random
import string
from typing import Optional
from sqlalchemy.orm import Session
from models import URLMapping


def generate_short_code(length: int = 6) -> str:
    """
    Generate a unique 6-character short code using alphanumeric characters.
    
    Args:
        length: Length of the short code (default 6)
    
    Returns:
        A random alphanumeric string
    """
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))


def get_unique_short_code(db: Session, max_attempts: int = 10) -> Optional[str]:
    """
    Generate a unique short code that doesn't already exist in database.
    
    Args:
        db: Database session
        max_attempts: Maximum attempts to generate unique code (prevents infinite loops)
    
    Returns:
        Unique short code or None if unable to generate
    """
    for attempt in range(max_attempts):
        short_code = generate_short_code()
        
        # Check if this code already exists
        existing = db.query(URLMapping).filter(
            URLMapping.short_code == short_code
        ).first()
        
        if not existing:
            return short_code
    
    return None  # Failed to generate unique code after max attempts


def is_valid_url(url: str) -> bool:
    """
    Basic URL validation.
    
    Args:
        url: URL string to validate
    
    Returns:
        True if URL appears valid, False otherwise
    """
    return url.startswith(('http://', 'https://')) and len(url) > 0
