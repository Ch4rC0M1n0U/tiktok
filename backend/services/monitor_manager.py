import asyncio
from typing import Dict
from .tiktok_monitor import TikTokLiveRecorder
import logging

logger = logging.getLogger(__name__)

class MonitorManager:
    def __init__(self):
        self.monitors: Dict[str, TikTokLiveRecorder] = {}
        self.tasks: Dict[str, asyncio.Task] = {}
    
    async def start_monitoring(self, username: str, callbacks: dict = None):
        """Start monitoring a TikTok account"""
        if username in self.monitors:
            logger.warning(f"Already monitoring @{username}")
            return False
        
        try:
            monitor = TikTokLiveRecorder(username)
            
            # Set callbacks if provided
            if callbacks:
                for event_type, callback in callbacks.items():
                    monitor.set_callback(event_type, callback)
            
            self.monitors[username] = monitor
            
            # Start monitoring in background
            task = asyncio.create_task(monitor.start())
            self.tasks[username] = task
            
            logger.info(f"Started monitoring @{username}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start monitoring @{username}: {e}")
            return False
    
    async def stop_monitoring(self, username: str):
        """Stop monitoring a TikTok account"""
        if username not in self.monitors:
            return False
        
        try:
            monitor = self.monitors[username]
            await monitor.stop()
            
            # Cancel task
            if username in self.tasks:
                self.tasks[username].cancel()
                try:
                    await self.tasks[username]
                except asyncio.CancelledError:
                    pass
                del self.tasks[username]
            
            del self.monitors[username]
            logger.info(f"Stopped monitoring @{username}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to stop monitoring @{username}: {e}")
            return False
    
    def is_monitoring(self, username: str) -> bool:
        return username in self.monitors
    
    def get_active_monitors(self) -> list:
        return list(self.monitors.keys())

monitor_manager = MonitorManager()
