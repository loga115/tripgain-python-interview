## Flight Search API

Simple FastAPI wrapper around Playwright flight scraper.

### Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
python -m playwright install

# Run the API server
uvicorn api:app --host 0.0.0.0 --port 8000
```

### Usage

**Endpoint:** `GET /flight-search`

**Parameters:**
- `origin` (required): Origin city (e.g., "Bangalore")
- `destination` (required): Destination city (e.g., "Delhi") 
- `journey_date` (optional): Journey date in YYYY-MM-DD format

**Example:**
```
GET /flight-search?origin=Bangalore&destination=Delhi&journey_date=2025-10-18
```

**Response format:**
```json
[
  {
    "airline": "IndiGo",
    "flight_number": "6E-123",
    "departure": "06:30",
    "arrival": "09:10", 
    "price": "₹5,450",
    "origin": "Bangalore",
    "destination": "Delhi",
    "searchdatetime": "2025-10-17T09:10:00Z"
  }
]
```

### Running

```bash
# Start server
uvicorn api:app --reload

# Test endpoint
curl "http://localhost:8000/flight-search?origin=Bangalore&destination=Delhi"
```