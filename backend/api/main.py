from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List
import socketio
import os
from datetime import datetime
import json
import logging

from models.database import SessionLocal, MonitoredAccount, LiveRecording, init_db
from services.monitor_manager import monitor_manager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="TikTok Live Monitor API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Socket.IO for real-time updates
sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')
socket_app = socketio.ASGIApp(sio, app)

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# WebSocket connections manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting: {e}")

manager = ConnectionManager()

# Initialize database on startup
@app.on_event("startup")
async def startup():
    logger.info("Initializing database...")
    init_db()
    logger.info("Database initialized!")

# ===== API ROUTES =====

@app.get("/")
async def root():
    return {"message": "TikTok Live Monitor API", "version": "1.0.0"}

@app.get("/api/accounts")
async def get_accounts(db: Session = Depends(get_db)):
    """Get all monitored accounts"""
    accounts = db.query(MonitoredAccount).all()
    return accounts

@app.post("/api/accounts")
async def add_account(username: str, db: Session = Depends(get_db)):
    """Add a new account to monitor"""
    # Check if already exists
    existing = db.query(MonitoredAccount).filter(MonitoredAccount.username == username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Account already exists")
    
    account = MonitoredAccount(username=username)
    db.add(account)
    db.commit()
    db.refresh(account)
    
    # Start monitoring if active
    if account.is_active:
        callbacks = {
            "connect": lambda data: manager.broadcast({"type": "live_started", "data": data}),
            "disconnect": lambda data: manager.broadcast({"type": "live_ended", "data": data}),
            "message": lambda data: manager.broadcast({"type": "chat_message", "username": username, "data": data}),
            "viewers": lambda data: manager.broadcast({"type": "viewers", "username": username, "data": data})
        }
        await monitor_manager.start_monitoring(username, callbacks)
    
    return account

@app.delete("/api/accounts/{username}")
async def delete_account(username: str, db: Session = Depends(get_db)):
    """Delete a monitored account"""
    account = db.query(MonitoredAccount).filter(MonitoredAccount.username == username).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    # Stop monitoring
    await monitor_manager.stop_monitoring(username)
    
    db.delete(account)
    db.commit()
    return {"message": f"Account @{username} deleted"}

@app.post("/api/accounts/{username}/toggle")
async def toggle_account(username: str, db: Session = Depends(get_db)):
    """Toggle monitoring for an account"""
    account = db.query(MonitoredAccount).filter(MonitoredAccount.username == username).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    account.is_active = not account.is_active
    db.commit()
    
    if account.is_active:
        callbacks = {
            "connect": lambda data: manager.broadcast({"type": "live_started", "data": data}),
            "disconnect": lambda data: manager.broadcast({"type": "live_ended", "data": data}),
            "message": lambda data: manager.broadcast({"type": "chat_message", "username": username, "data": data}),
            "viewers": lambda data: manager.broadcast({"type": "viewers", "username": username, "data": data})
        }
        await monitor_manager.start_monitoring(username, callbacks)
    else:
        await monitor_manager.stop_monitoring(username)
    
    return account

@app.get("/api/recordings")
async def get_recordings(db: Session = Depends(get_db)):
    """Get all recordings"""
    recordings = db.query(LiveRecording).order_by(LiveRecording.started_at.desc()).all()
    return recordings

@app.get("/api/recordings/{recording_id}/video")
async def download_video(recording_id: int, db: Session = Depends(get_db)):
    """Download video file"""
    recording = db.query(LiveRecording).filter(LiveRecording.id == recording_id).first()
    if not recording or not recording.video_path:
        raise HTTPException(status_code=404, detail="Recording not found")
    
    if not os.path.exists(recording.video_path):
        raise HTTPException(status_code=404, detail="Video file not found")
    
    return FileResponse(recording.video_path, media_type="video/mp4", filename=os.path.basename(recording.video_path))

@app.get("/api/recordings/{recording_id}/chat")
async def download_chat(recording_id: int, db: Session = Depends(get_db)):
    """Download chat file"""
    recording = db.query(LiveRecording).filter(LiveRecording.id == recording_id).first()
    if not recording or not recording.chat_path:
        raise HTTPException(status_code=404, detail="Recording not found")
    
    if not os.path.exists(recording.chat_path):
        raise HTTPException(status_code=404, detail="Chat file not found")
    
    with open(recording.chat_path, 'r', encoding='utf-8') as f:
        chat_data = json.load(f)
    
    return chat_data

@app.get("/api/status")
async def get_status():
    """Get monitoring status"""
    active = monitor_manager.get_active_monitors()
    return {
        "active_monitors": active,
        "count": len(active)
    }

# WebSocket endpoint
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(socket_app, host="0.0.0.0", port=8000)
