"""
WebSocket Manager for real-time updates
Handles WebSocket connections and broadcasting updates to connected clients
"""

import json
import logging
from typing import Dict, List, Any
from fastapi import WebSocket
import asyncio

logger = logging.getLogger(__name__)

class WebSocketManager:
    """Manages WebSocket connections for real-time updates"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.client_subscriptions: Dict[str, List[str]] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str):
        """Accept WebSocket connection"""
        await websocket.accept()
        self.active_connections[client_id] = websocket
        self.client_subscriptions[client_id] = []
        logger.info(f"Client {client_id} connected via WebSocket")
        
        # Send welcome message
        await self.send_to_client(client_id, {
            "type": "connection_established",
            "client_id": client_id,
            "message": "Connected to AI Sales & Marketing Assistant"
        })
    
    def disconnect(self, client_id: str):
        """Remove WebSocket connection"""
        if client_id in self.active_connections:
            del self.active_connections[client_id]
        if client_id in self.client_subscriptions:
            del self.client_subscriptions[client_id]
        logger.info(f"Client {client_id} disconnected")
    
    async def send_to_client(self, client_id: str, message: Dict[str, Any]):
        """Send message to specific client"""
        if client_id in self.active_connections:
            try:
                websocket = self.active_connections[client_id]
                await websocket.send_text(json.dumps(message))
            except Exception as e:
                logger.error(f"Error sending message to client {client_id}: {e}")
                self.disconnect(client_id)
    
    async def broadcast_to_all(self, message: Dict[str, Any]):
        """Broadcast message to all connected clients"""
        if not self.active_connections:
            return
        
        disconnected_clients = []
        for client_id, websocket in self.active_connections.items():
            try:
                await websocket.send_text(json.dumps(message))
            except Exception as e:
                logger.error(f"Error broadcasting to client {client_id}: {e}")
                disconnected_clients.append(client_id)
        
        # Clean up disconnected clients
        for client_id in disconnected_clients:
            self.disconnect(client_id)
    
    async def broadcast_to_subscribers(self, topic: str, message: Dict[str, Any]):
        """Broadcast message to clients subscribed to specific topic"""
        disconnected_clients = []
        
        for client_id, subscriptions in self.client_subscriptions.items():
            if topic in subscriptions:
                try:
                    websocket = self.active_connections[client_id]
                    await websocket.send_text(json.dumps({
                        **message,
                        "topic": topic
                    }))
                except Exception as e:
                    logger.error(f"Error sending to subscriber {client_id}: {e}")
                    disconnected_clients.append(client_id)
        
        # Clean up disconnected clients
        for client_id in disconnected_clients:
            self.disconnect(client_id)
    
    async def subscribe_client(self, client_id: str, topics: List[str]):
        """Subscribe client to specific topics"""
        if client_id in self.client_subscriptions:
            self.client_subscriptions[client_id].extend(topics)
            # Remove duplicates
            self.client_subscriptions[client_id] = list(set(self.client_subscriptions[client_id]))
            
            await self.send_to_client(client_id, {
                "type": "subscription_updated",
                "subscriptions": self.client_subscriptions[client_id]
            })
    
    async def unsubscribe_client(self, client_id: str, topics: List[str]):
        """Unsubscribe client from specific topics"""
        if client_id in self.client_subscriptions:
            for topic in topics:
                if topic in self.client_subscriptions[client_id]:
                    self.client_subscriptions[client_id].remove(topic)
            
            await self.send_to_client(client_id, {
                "type": "subscription_updated",
                "subscriptions": self.client_subscriptions[client_id]
            })
    
    def get_connection_count(self) -> int:
        """Get number of active connections"""
        return len(self.active_connections)
    
    def get_connected_clients(self) -> List[str]:
        """Get list of connected client IDs"""
        return list(self.active_connections.keys())
    
    async def send_agent_status_update(self, agent_name: str, status: Dict[str, Any]):
        """Send agent status update to subscribers"""
        await self.broadcast_to_subscribers("agent_status", {
            "type": "agent_status_update",
            "agent_name": agent_name,
            "status": status,
            "timestamp": status.get("last_activity")
        })
    
    async def send_activity_log_update(self, agent_name: str, log_entry: Dict[str, Any]):
        """Send new activity log entry to subscribers"""
        await self.broadcast_to_subscribers("activity_logs", {
            "type": "activity_log_update",
            "agent_name": agent_name,
            "log_entry": log_entry
        })
    
    async def send_strategy_generated(self, strategy_data: Dict[str, Any]):
        """Send strategy generation completion to subscribers"""
        await self.broadcast_to_subscribers("strategies", {
            "type": "strategy_generated",
            "strategy": strategy_data
        })
    
    async def send_performance_update(self, metric_data: Dict[str, Any]):
        """Send performance metric update to subscribers"""
        await self.broadcast_to_subscribers("performance", {
            "type": "performance_update",
            "metrics": metric_data
        })
    
    async def send_error_notification(self, error_data: Dict[str, Any]):
        """Send error notification to all clients"""
        await self.broadcast_to_all({
            "type": "error_notification",
            "error": error_data
        })

# Global instance to be used across the application
websocket_manager = WebSocketManager()