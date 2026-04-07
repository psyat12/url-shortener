# URL Shortener Backend API

A production-ready URL shortener API built with FastAPI and SQLite.

## Features

- **URL Shortening**: Convert long URLs to 6-character short codes
- **Unique Codes**: Automatic collision detection ensuring unique short codes
- **Click Tracking**: Track number of times each shortened URL is accessed
- **URL Validation**: Basic validation for HTTP/HTTPS URLs
- **RESTful API**: Clean, documented endpoints with automatic OpenAPI/Swagger docs
- **Error Handling**: Proper HTTP status codes and error messages

## Project Structure

```
.
├── main.py              # FastAPI application and route handlers
├── database.py          # SQLite configuration and session management
├── models.py            # SQLAlchemy ORM models
├── schemas.py           # Pydantic request/response schemas
├── utils.py             # Helper functions (short code generation, validation)
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Installation

### Using pip

```bash
# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn main:app --reload
```

### Using uv (recommended)

```bash
# Install uv (https://docs.astral.sh/uv/)
# Then run:
uv run main:app --reload
```

The API will be available at `http://localhost:8000`

## API Endpoints

### 1. Shorten URL

**Endpoint**: `POST /shorten`

**Request**:
```json
{
  "url": "https://www.example.com/very/long/url?param=value"
}
```

**Response** (201 Created):
```json
{
  "short_code": "aBc123",
  "short_url": "http://localhost:8000/aBc123",
  "original_url": "https://www.example.com/very/long/url?param=value",
  "created_at": "2024-01-15T10:30:45.123456"
}
```

### 2. Redirect to Original URL

**Endpoint**: `GET /{short_code}`

**Response**: HTTP 307 redirect to original URL

**Example**:
```bash
curl -L http://localhost:8000/aBc123
# Follows redirect to original URL
```

### 3. Get URL Statistics

**Endpoint**: `GET /stats/{short_code}`

**Response** (200 OK):
```json
{
  "short_code": "aBc123",
  "original_url": "https://www.example.com/very/long/url?param=value",
  "click_count": 42,
  "created_at": "2024-01-15T10:30:45.123456"
}
```

### 4. Health Check

**Endpoint**: `GET /health`

**Response** (200 OK):
```json
{
  "status": "healthy"
}
```

## Example Requests

### Using curl

```bash
# Create shortened URL
curl -X POST http://localhost:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.python.org/doc"}'

# Get statistics
curl http://localhost:8000/stats/aBc123

# Redirect (with -L flag to follow redirect)
curl -L http://localhost:8000/aBc123
```

### Using Python requests

```python
import requests

# Shorten URL
response = requests.post(
    "http://localhost:8000/shorten",
    json={"url": "https://www.example.com/long/url"}
)
print(response.json())

# Get stats
response = requests.get("http://localhost:8000/stats/aBc123")
print(response.json())

# Redirect
response = requests.get("http://localhost:8000/aBc123", allow_redirects=True)
print(response.url)  # Final URL after redirect
```

### Using JavaScript/Node.js

```javascript
// Shorten URL
const response = await fetch('http://localhost:8000/shorten', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ url: 'https://www.example.com/long/url' })
});
const data = await response.json();
console.log(data.short_url);

// Get stats
const statsResponse = await fetch('http://localhost:8000/stats/aBc123');
const stats = await statsResponse.json();
console.log(stats.click_count);
```

## Database

- **Type**: SQLite (url_shortener.db)
- **Location**: Created automatically in project root
- **Table**: `url_mappings`
  - `id` (Integer, PK)
  - `short_code` (String, unique)
  - `original_url` (String, max 2048 chars)
  - `created_at` (DateTime)
  - `click_count` (Integer)

## API Documentation

Once running, view interactive API docs:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Error Handling

- `400 Bad Request`: Invalid URL format
- `404 Not Found`: Short code doesn't exist
- `500 Internal Server Error`: Unable to generate unique code (rare)

## Configuration

### Environment Variables

Create a `.env` file (optional):

```
BASE_URL=http://localhost:8000
DATABASE_URL=sqlite:///./url_shortener.db
```

## Production Deployment

```bash
# Start with gunicorn + uvicorn workers
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

For Vercel, use the Python services template:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

## Code Quality

- Clean separation of concerns
- Well-documented functions and endpoints
- Type hints throughout
- Pydantic validation for all inputs
- SQLAlchemy ORM for database safety
- Comprehensive error handling

## Future Enhancements

- Custom short codes (user-provided)
- Expiration dates for links
- Password-protected links
- API authentication/rate limiting
- Link deletion
- Batch URL shortening
- Analytics dashboard
