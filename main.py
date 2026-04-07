"""
Main entry point for URL shortener API.
FastAPI application with routes for shortening URLs and redirecting.
"""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from database import get_db, init_db
from models import URLMapping
from schemas import URLShortenRequest, URLShortenResponse, URLStatsResponse
from utils import get_unique_short_code
import os

# Initialize FastAPI application
app = FastAPI(
    title="URL Shortener API",
    description="A production-ready URL shortener built with FastAPI and SQLite",
    version="1.0.0"
)

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    """Initialize database tables on application startup."""
    init_db()
    print("Database initialized successfully")


@app.get("/", tags=["Root"])
def read_root():
    """Root endpoint with API information."""
    return {
        "message": "URL Shortener API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "POST /shorten": "Create a shortened URL",
            "GET /{short_code}": "Redirect to original URL",
            "GET /stats/{short_code}": "Get statistics for a shortened URL"
        }
    }


@app.post("/shorten", response_model=URLShortenResponse, tags=["URLs"])
def shorten_url(
    request: URLShortenRequest,
    db: Session = Depends(get_db)
):
    """
    Create a shortened URL.
    
    Request body:
    - url (string): The long URL to shorten. Must start with http:// or https://
    
    Returns:
    - short_code: The generated 6-character code
    - short_url: The full shortened URL (base_url + short_code)
    - original_url: The original URL provided
    - created_at: Timestamp of creation
    
    Example:
        POST /shorten
        {"url": "https://www.example.com/very/long/url"}
        
        Response:
        {
            "short_code": "aBc123",
            "short_url": "http://localhost:8000/aBc123",
            "original_url": "https://www.example.com/very/long/url",
            "created_at": "2024-01-15T10:30:45"
        }
    """
    # Generate unique short code
    short_code = get_unique_short_code(db)
    if not short_code:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to generate unique short code. Please try again."
        )
    
    # Create new URL mapping
    db_url = URLMapping(
        short_code=short_code,
        original_url=request.url
    )
    
    # Save to database
    db.add(db_url)
    db.commit()
    db.refresh(db_url)
    
    # Construct short URL (in production, use your domain)
    base_url = os.getenv("BASE_URL", "http://localhost:8000")
    short_url = f"{base_url}/{short_code}"
    
    return {
        "short_code": db_url.short_code,
        "short_url": short_url,
        "original_url": db_url.original_url,
        "created_at": db_url.created_at
    }


@app.get("/{short_code}", tags=["URLs"])
def redirect_to_url(short_code: str, db: Session = Depends(get_db)):
    """
    Redirect to the original URL for a given short code.
    Increments click counter on successful redirect.
    
    Parameters:
    - short_code: The 6-character short code
    
    Returns:
    - HTTP 307 redirect to original URL
    - HTTP 404 if short code not found
    
    Example:
        GET /aBc123
        -> Redirects to: https://www.example.com/very/long/url
    """
    # Find the URL mapping
    db_url = db.query(URLMapping).filter(
        URLMapping.short_code == short_code
    ).first()
    
    if not db_url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Short code '{short_code}' not found"
        )
    
    # Increment click counter
    db_url.click_count += 1
    db.commit()
    
    # Redirect to original URL
    return RedirectResponse(url=db_url.original_url, status_code=307)


@app.get("/stats/{short_code}", response_model=URLStatsResponse, tags=["Stats"])
def get_url_stats(short_code: str, db: Session = Depends(get_db)):
    """
    Get statistics for a shortened URL.
    
    Parameters:
    - short_code: The 6-character short code
    
    Returns:
    - short_code: The short code
    - original_url: The original URL
    - click_count: Number of times this URL has been accessed
    - created_at: Timestamp of creation
    
    Example:
        GET /stats/aBc123
        
        Response:
        {
            "short_code": "aBc123",
            "original_url": "https://www.example.com/very/long/url",
            "click_count": 42,
            "created_at": "2024-01-15T10:30:45"
        }
    """
    # Find the URL mapping
    db_url = db.query(URLMapping).filter(
        URLMapping.short_code == short_code
    ).first()
    
    if not db_url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Short code '{short_code}' not found"
        )
    
    return db_url


# Health check endpoint
@app.get("/health", tags=["Health"])
def health_check():
    """Health check endpoint for monitoring."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    
    # Run the application with: uvicorn main:app --reload
    # In production, use: uvicorn main:app --host 0.0.0.0 --port 8000
    uvicorn.run(app, host="0.0.0.0", port=8000)
