# AI Card Assistant Server

FastAPI backend for AR card game assistant.

## Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt

# Run development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Docker

```bash
docker build -t ai-card-assistant .
docker run -p 8000:8000 ai-card-assistant
```

## API Endpoints

- `POST /api/v1/recognize` - Recognize cards/tiles from image
- `POST /api/v1/analyze` - Analyze game state and get recommendations
- `POST /api/v1/voice` - Process voice commands
- `GET /api/v1/games` - List supported games
- `WS /api/v1/ws/stream` - Real-time video stream processing