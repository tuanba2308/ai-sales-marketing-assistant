"""
Pydantic models for API request/response validation
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime

# Product models
class ProductInput(BaseModel):
    """Input model for creating a product"""
    name: Optional[str] = Field(None, description="Product name (optional, will be generated if not provided)")
    description: str = Field(..., description="Product description", min_length=10, max_length=1000)
    category: Optional[str] = Field(None, description="Product category")

class ProductResponse(BaseModel):
    """Response model for product data"""
    id: int
    name: str
    description: str
    category: Optional[str]
    status: str
    created_at: datetime
    message: Optional[str] = None

    class Config:
        from_attributes = True

# Strategy models
class StrategyResponse(BaseModel):
    """Response model for marketing strategy data"""
    id: int
    product_id: int
    agent_name: str
    strategy_data: Dict[str, Any]
    created_at: datetime
    performance_score: Optional[float]
    implementation_status: str

    class Config:
        from_attributes = True

# Agent models
class AgentStatusResponse(BaseModel):
    """Response model for agent status"""
    name: str
    status: str
    config: Dict[str, Any]
    memory_size: int
    total_tasks: int
    successful_tasks: int
    success_rate: float
    last_activity: Optional[str]
    recent_activity: List[Dict[str, Any]]

# Activity log models
class ActivityLogResponse(BaseModel):
    """Response model for activity log entries"""
    id: int
    agent_name: str
    action_type: str
    message: str
    timestamp: datetime
    product_id: Optional[int]
    duration_ms: Optional[int]
    metadata: Dict[str, Any]

    class Config:
        from_attributes = True

# Performance metric models
class PerformanceMetricInput(BaseModel):
    """Input model for performance metrics"""
    strategy_id: int = Field(..., description="Strategy ID")
    metric_name: str = Field(..., description="Metric name (e.g., conversion_rate, revenue)")
    metric_value: float = Field(..., description="Metric value")
    metric_unit: Optional[str] = Field(None, description="Metric unit (e.g., %, $, count)")
    source: Optional[str] = Field(None, description="Data source (e.g., google_analytics, manual)")

class PerformanceMetricResponse(BaseModel):
    """Response model for performance metrics"""
    id: int
    strategy_id: int
    metric_name: str
    metric_value: float
    metric_unit: Optional[str]
    recorded_at: datetime
    source: Optional[str]

    class Config:
        from_attributes = True

# WebSocket message models
class WebSocketMessage(BaseModel):
    """Base WebSocket message model"""
    type: str
    timestamp: Optional[str] = None

class AgentStatusUpdate(WebSocketMessage):
    """Agent status update message"""
    agent_name: str
    status: Dict[str, Any]

class ActivityLogUpdate(WebSocketMessage):
    """Activity log update message"""
    agent_name: str
    log_entry: Dict[str, Any]

class StrategyGeneratedUpdate(WebSocketMessage):
    """Strategy generation completion message"""
    strategy: Dict[str, Any]

class PerformanceUpdate(WebSocketMessage):
    """Performance metric update message"""
    metrics: Dict[str, Any]

class ErrorNotification(WebSocketMessage):
    """Error notification message"""
    error: Dict[str, Any]

# Dashboard analytics models
class DashboardAnalytics(BaseModel):
    """Dashboard analytics data"""
    products: Dict[str, int]
    strategies: Dict[str, Any]
    activity: Dict[str, Any]
    generated_at: str