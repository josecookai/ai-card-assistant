# AI Card Assistant

🎴 **AI-powered AR glasses assistant for Mahjong, Guandan, and Texas Hold'em**

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)

An AR glasses-based card game assistant that uses computer vision and AI to recognize cards/tiles, calculate odds, and provide real-time strategy recommendations.

Inspired by [AR-Mahjong-Assistant](https://github.com/LYiHub/AR-Mahjong-Assistant-preview)

---

## 🌟 Features

### Supported Games
- 🀄 **Mahjong (麻将)** - Chinese/Japanese/Riichi variants
- 🃏 **Guandan (掼蛋)** - Popular Chinese card game
- ♠️ **Texas Hold'em** - Poker with AI odds calculation

### Core Capabilities
- 📷 **Real-time Card Recognition** - YOLOv8 + ONNX for local inference
- 🧠 **AI Strategy Engine** - LLM-powered recommendations
- 🥽 **AR Display** - Real-time overlay on Rokid/Meta Glass
- 🎙️ **Voice Interaction** - Whisper + LLM for natural commands
- 🔒 **Privacy First** - All processing local, no cloud upload

---

## 🏗 Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   AR Glasses    │────▶│   Local Server  │────▶│   AI Engine     │
│  (Rokid/XREAL)  │◄────│   (FastAPI)     │◄────│   (LLM + CV)    │
└─────────────────┘     └─────────────────┘     └─────────────────┘
        │                                               │
        │            ┌─────────────────┐                │
        └───────────▶│  Game Logic     │◄───────────────┘
                     │  (Mahjong/      │
                     │   Poker/        │
                     │   Guandan)      │
                     └─────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Docker & Docker Compose
- AR glasses (Rokid Max, XREAL Air, or Meta Glass)
- Android Studio (for client development)

### 1. Clone & Setup
```bash
git clone https://github.com/yourusername/ai-card-assistant.git
cd ai-card-assistant

# Setup server
cd server
cp .env.example .env
# Edit .env with your LLM config
```

### 2. Docker Deploy
```bash
docker-compose up -d --build
```

### 3. Client Setup
```bash
# Android AR Glass client
cd client/android
# Open in Android Studio, update SERVER_BASE_URL
```

---

## 📁 Project Structure

```
ai-card-assistant/
├── server/                 # FastAPI backend
│   ├── app/               # API routes
│   ├── core/              # Game engines
│   │   ├── mahjong/       # Mahjong logic
│   │   ├── guandan/       # Guandan logic  
│   │   └── poker/         # Texas Hold'em logic
│   ├── models/            # YOLO models
│   └── games/             # Game state management
├── client/                # AR glass clients
│   ├── android/           # Rokid/XREAL Android app
│   ├── ios/               # Vision Pro (future)
│   └── unity/             # Cross-platform Unity (future)
├── docs/                  # Documentation
└── scripts/               # Training & utilities
```

---

## 🎮 Game Modes

### Mahjong Assistant
- Real-time tile recognition
- Shanten (向听) calculation
- Waiting tile analysis
- Discard recommendations
- Voice command: "What should I discard?"

### Guandan Assistant  
- Card combination recognition
- Level progression tracking
- Bomb/combo detection
- Partner signal analysis
- Voice: "Can I play this?"

### Texas Hold'em Assistant
- Hole card recognition
- Real-time odds calculation
- Pot odds + implied odds
- Opponent range analysis
- Voice: "What's my equity?"

---

## 🔧 Configuration

### Server `.env`
```env
LLM_BASE_URL=http://localhost:1234/v1
LLM_API_KEY=your-key
LLM_MODEL=qwen2.5-7b

# Vision Model
YOLO_MODEL_PATH=./models/yolov8n-cards.onnx
CONFIDENCE_THRESHOLD=0.7

# Game Settings
DEFAULT_GAME=mahjong
ENABLE_VOICE=true
```

### Client Config
```kotlin
// AppConfig.kt
const val SERVER_BASE_URL = "http://192.168.1.100:8000"
const val GAME_MODE = "mahjong" // or "guandan", "poker"
const val AR_DISPLAY_MODE = "overlay" // or "sidebar"
```

---

## 🛠 Development

### Training Custom Models
```bash
# Prepare dataset
python scripts/prepare_dataset.py --game mahjong

# Train YOLO
python scripts/train_yolo.py --data data/mahjong.yaml --epochs 100

# Convert to ONNX
python scripts/export_onnx.py --weights best.pt
```

### Adding New Games
1. Create `server/core/{game}/`
2. Implement `GameEngine` interface
3. Add recognition labels to YOLO dataset
4. Update client game selector

---

## 📱 Supported Devices

| Device | Status | Notes |
|--------|--------|-------|
| Rokid Max | ✅ Supported | Primary target |
| XREAL Air | ✅ Supported | Tested |
| Meta Glass | 🔄 WIP | Need SDK access |
| Apple Vision Pro | 📋 Planned | iOS client |

---

## ⚠️ Disclaimer

This project is for **educational and entertainment purposes only**. 

- 🚫 **Do not use for illegal gambling**
- 🚫 **Do not use in casinos or regulated gaming**
- ✅ **Use in private friendly games only**
- ✅ **Check local laws before use**

The developers assume no liability for misuse of this software.

---

## 📝 License

MIT License - see [LICENSE](LICENSE)

---

## 🙏 Credits

- Inspired by [AR-Mahjong-Assistant-preview](https://github.com/LYiHub/AR-Mahjong-Assistant-preview)
- YOLOv8 by Ultralytics
- FastAPI by Sebastián Ramírez

---

## 📞 Contact

- Issues: [GitHub Issues](https://github.com/yourusername/ai-card-assistant/issues)
- Discussions: [GitHub Discussions](https://github.com/yourusername/ai-card-assistant/discussions)

**Made with ❤️ by AI enthusiasts**