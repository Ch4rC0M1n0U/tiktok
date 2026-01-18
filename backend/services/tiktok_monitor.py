from TikTokLive import TikTokLiveClient
from TikTokLive.events import (
    ConnectEvent, DisconnectEvent, CommentEvent, 
    LikeEvent, GiftEvent, FollowEvent, ViewerCountUpdateEvent
)
import subprocess
import json
import asyncio
import os
from datetime import datetime
from typing import Dict, List, Callable
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TikTokLiveRecorder:
    def __init__(self, username: str, output_dir: str = "/recordings"):
        self.username = username
        self.output_dir = output_dir
        self.client = TikTokLiveClient(unique_id=f"@{username}")
        self.recording = False
        self.ffmpeg_process = None
        self.video_file = None
        self.chat_file = None
        self.chat_data = []
        self.room_id = None
        self.started_at = None
        self.viewer_count_max = 0
        self.callbacks = {}
        
        # Register event handlers
        self.client.add_listener(ConnectEvent, self.on_connect)
        self.client.add_listener(DisconnectEvent, self.on_disconnect)
        self.client.add_listener(CommentEvent, self.on_comment)
        self.client.add_listener(LikeEvent, self.on_like)
        self.client.add_listener(GiftEvent, self.on_gift)
        self.client.add_listener(FollowEvent, self.on_follow)
        self.client.add_listener(ViewerCountUpdateEvent, self.on_viewer_count)
    
    def set_callback(self, event_type: str, callback: Callable):
        """Set callback for real-time events (for WebSocket)"""
        self.callbacks[event_type] = callback
    
    async def on_connect(self, event: ConnectEvent):
        self.room_id = event.room_id
        self.started_at = datetime.utcnow()
        logger.info(f"✅ Connected to @{self.username}'s live stream! Room: {self.room_id}")
        
        # Prepare filenames
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.video_file = f"{self.output_dir}/{self.username}_{timestamp}.mp4"
        self.chat_file = f"{self.output_dir}/{self.username}_{timestamp}_chat.json"
        
        # Get stream URL
        try:
            room_info = await self.client.retrieve_room_info()
            stream_url = room_info.get("stream_url", {}).get("hls_pull_url")
            
            if stream_url:
                # Start FFmpeg recording
                self.ffmpeg_process = subprocess.Popen([
                    'ffmpeg', '-y',
                    '-i', stream_url,
                    '-c', 'copy',
                    '-bsf:a', 'aac_adtstoasc',
                    '-movflags', '+faststart',
                    self.video_file
                ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                
                self.recording = True
                logger.info(f"🎥 Recording video to: {self.video_file}")
                
                if self.callbacks.get("connect"):
                    await self.callbacks["connect"]({
                        "username": self.username,
                        "room_id": self.room_id,
                        "video_file": self.video_file
                    })
        except Exception as e:
            logger.error(f"Error starting recording: {e}")
    
    async def on_disconnect(self, event: DisconnectEvent):
        logger.info(f"❌ Disconnected from @{self.username}'s stream")
        
        # Stop video recording
        if self.ffmpeg_process:
            self.ffmpeg_process.terminate()
            try:
                self.ffmpeg_process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.ffmpeg_process.kill()
            logger.info(f"✅ Video saved: {self.video_file}")
        
        # Save chat to JSON
        if self.chat_data:
            with open(self.chat_file, 'w', encoding='utf-8') as f:
                json.dump(self.chat_data, f, ensure_ascii=False, indent=2)
            logger.info(f"✅ Chat saved: {self.chat_file}")
            logger.info(f"📊 Total messages: {len(self.chat_data)}")
        
        if self.callbacks.get("disconnect"):
            await self.callbacks["disconnect"]({
                "username": self.username,
                "video_file": self.video_file,
                "chat_file": self.chat_file,
                "message_count": len(self.chat_data),
                "viewer_count_max": self.viewer_count_max
            })
        
        self.recording = False
    
    async def on_comment(self, event: CommentEvent):
        chat_entry = {
            "type": "comment",
            "timestamp": datetime.utcnow().isoformat(),
            "user_id": event.user.unique_id,
            "nickname": event.user.nickname,
            "message": event.comment
        }
        self.chat_data.append(chat_entry)
        
        if self.callbacks.get("message"):
            await self.callbacks["message"](chat_entry)
    
    async def on_like(self, event: LikeEvent):
        chat_entry = {
            "type": "like",
            "timestamp": datetime.utcnow().isoformat(),
            "user_id": event.user.unique_id,
            "count": event.count
        }
        self.chat_data.append(chat_entry)
        
        if self.callbacks.get("message"):
            await self.callbacks["message"](chat_entry)
    
    async def on_gift(self, event: GiftEvent):
        chat_entry = {
            "type": "gift",
            "timestamp": datetime.utcnow().isoformat(),
            "user_id": event.user.unique_id,
            "gift_name": event.gift.name,
            "count": event.count
        }
        self.chat_data.append(chat_entry)
        
        if self.callbacks.get("message"):
            await self.callbacks["message"](chat_entry)
    
    async def on_follow(self, event: FollowEvent):
        chat_entry = {
            "type": "follow",
            "timestamp": datetime.utcnow().isoformat(),
            "user_id": event.user.unique_id,
            "nickname": event.user.nickname
        }
        self.chat_data.append(chat_entry)
        
        if self.callbacks.get("message"):
            await self.callbacks["message"](chat_entry)
    
    async def on_viewer_count(self, event: ViewerCountUpdateEvent):
        if event.viewer_count > self.viewer_count_max:
            self.viewer_count_max = event.viewer_count
        
        if self.callbacks.get("viewers"):
            await self.callbacks["viewers"]({
                "count": event.viewer_count,
                "max": self.viewer_count_max
            })
    
    async def start(self):
        logger.info(f"🔍 Connecting to @{self.username}'s live stream...")
        try:
            await self.client.connect()
        except Exception as e:
            logger.error(f"Failed to connect: {e}")
            raise
    
    async def stop(self):
        if self.client and self.client.connected:
            await self.client.disconnect()
