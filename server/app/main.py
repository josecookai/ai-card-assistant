"""
AI Card Assistant Server
FastAPI backend for AR card game assistant
"""

import os
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, File, UploadFile, WebSocket, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import game engines
from core.mahjong.engine import MahjongEngine
from core.guandan.engine import GuandanEngine
from core.poker.engine import PokerEngine
from core.vision.recognizer import CardRecognizer
from core.voice.processor import VoiceProcessor

# Global instances
recognizer: Optional[CardRecognizer] = None
voice_processor: Optional[VoiceProcessor] = None
game_engines = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    global recognizer, voice_processor, game_engines
    
    # Initialize vision model
    model_path = os.getenv("YOLO_MODEL_PATH", "./models/yolov8n-cards.onnx")
    recognizer = CardRecognizer(model_path)
    
    # Initialize voice processor
    voice_processor = VoiceProcessor()
    
    # Initialize game engines
    game_engines = {
        "mahjong": MahjongEngine(),
        "guandan": GuandanEngine(),
        "poker": PokerEngine(),
    }
    
    print("✅ Server initialized")
    yield
    
    # Cleanup
    print("🛑 Server shutting down")


app = FastAPI(
    title="AI Card Assistant API",
    description="AR glasses-based card game assistant",
    version="0.1.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files for debug UI
app.mount("/static", StaticFiles(directory="static"), name="static")


# Pydantic models
class GameState(BaseModel):
    game_type: str  # mahjong, guandan, poker
    hand: list
    table: Optional[list] = None
    context: Optional[dict] = None


class AnalysisResult(BaseModel):
    recommendation: str
    confidence: float
    alternatives: list
    reasoning: str


class VoiceCommand(BaseModel):
    text: str
    game_type: str


# Routes
@app.get("/")
async def root():
    return {
        "name": "AI Card Assistant",
        "version": "0.1.0",
        "games": list(game_engines.keys())
    }


@app.get("/api/v1/games")
async def list_games():
    """List supported games"""
    return {
        "games": [
            {"id": "mahjong", "name": "Mahjong", "name_zh": "麻将"},
            {"id": "guandan", "name": "Guandan", "name_zh": "掼蛋"},
            {"id": "poker", "name": "Texas Hold'em", "name_zh": "德州扑克"},
        ]
    }


@app.post("/api/v1/recognize")
async def recognize_cards(
    image: UploadFile = File(...),
    game_type: str = "mahjong"
):
    """Recognize cards/tiles from image"""
    if game_type not in game_engines:
        raise HTTPException(status_code=400, detail=f"Unknown game: {game_type}")
    
    contents = await image.read()
    result = recognizer.recognize(contents, game_type)
    
    return {
        "game_type": game_type,
        "detected": result["cards"],
        "confidence": result["confidence"],
        "processing_time_ms": result["time_ms"]
    }


@app.post("/api/v1/analyze", response_model=AnalysisResult)
async def analyze_game(state: GameState):
    """Analyze game state and get recommendations"""
    if state.game_type not in game_engines:
        raise HTTPException(status_code=400, detail=f"Unknown game: {state.game_type}")
    
    engine = game_engines[state.game_type]
    result = engine.analyze(state.hand, state.table, state.context)
    
    return AnalysisResult(
        recommendation=result["recommendation"],
        confidence=result["confidence"],
        alternatives=result.get("alternatives", []),
        reasoning=result["reasoning"]
    )


@app.post("/api/v1/voice")
async def process_voice(command: VoiceCommand):
    """Process voice command"""
    if command.game_type not in game_engines:
        raise HTTPException(status_code=400, detail=f"Unknown game: {command.game_type}")
    
    result = voice_processor.process(command.text, command.game_type)
    
    return {
        "intent": result["intent"],
        "response": result["response"],
        "action": result.get("action")
    }


@app.websocket("/api/v1/ws/stream")
async def websocket_stream(websocket: WebSocket):
    """Real-time video stream processing"""
    await websocket.accept()
    
    try:
        while True:
            # Receive frame
            data = await websocket.receive_bytes()
            
            # Process frame
            result = recognizer.recognize_frame(data)
            
            # Send result
            await websocket.send_json({
                "detected": result["cards"],
                "timestamp": result["timestamp"]
            })
            
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        await websocket.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)