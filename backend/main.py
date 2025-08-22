from fastapi import FastAPI, WebSocket, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from backend.agents.tutor_agent import TutorAgent
from backend.utils.voice_processor import VoiceProcessor
import os
import uuid
from pathlib import Path

app = FastAPI(title="Tutor AI Futurista")

# Configuración
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")
os.makedirs("static/audio", exist_ok=True)

tutor = TutorAgent()
voice_processor = VoiceProcessor()

# WebSocket para comunicación en tiempo real
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()
            
            if data["type"] == "text":
                response = tutor.generate_response(data["content"])
                await websocket.send_json({
                    "type": "text",
                    "content": response
                })
                
                # Convertir a voz
                audio_path = voice_processor.text_to_speech(response)
                await websocket.send_json({
                    "type": "audio",
                    "path": audio_path
                })
                
            elif data["type"] == "audio":
                text = voice_processor.speech_to_text(data["path"])
                response = tutor.generate_response(text)
                await websocket.send_json({
                    "type": "text",
                    "content": response
                })
                
    except Exception as e:
        print(f"Error: {e}")

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})