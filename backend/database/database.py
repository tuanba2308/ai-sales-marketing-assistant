"""
Database configuration and models for AI Sales & Marketing Assistant
Using SQLAlchemy with SQLite for simplicity and portability
"""

from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.sql import func
from datetime import datetime
import json
from typing import Optional, Dict, Any

from config.settings import settings

# Create SQLAlchemy engine
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Models

class Product(Base):
    """Product model for storing product information"""
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    status = Column(String(50), default="active")  # active, paused, archived
    
    # Relationships
    strategies = relationship("MarketingStrategy", back_populates="product")
    activity_logs = relationship("ActivityLog", back_populates="product")
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "category": self.category,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "status": self.status
        }

class AgentProfile(Base):
    """Agent profile model for storing agent configuration and state"""
    __tablename__ = "agent_profiles"
    
    name = Column(String(100), primary_key=True)
    config = Column(Text, nullable=False)  # JSON config
    memory = Column(Text, nullable=True)   # JSON memory/context
    status = Column(String(50), default="idle")  # idle, processing, error, active
    last_activity = Column(DateTime, default=func.now())
    created_at = Column(DateTime, default=func.now())
    total_tasks = Column(Integer, default=0)
    successful_tasks = Column(Integer, default=0)
    
    def get_config(self) -> Dict[str, Any]:
        """Parse and return agent config as dictionary"""
        try:
            return json.loads(self.config) if self.config else {}
        except json.JSONDecodeError:
            return {}
    
    def set_config(self, config: Dict[str, Any]):
        """Set agent config from dictionary"""
        self.config = json.dumps(config)
    
    def get_memory(self) -> Dict[str, Any]:
        """Parse and return agent memory as dictionary"""
        try:
            return json.loads(self.memory) if self.memory else {}
        except json.JSONDecodeError:
            return {}
    
    def set_memory(self, memory: Dict[str, Any]):
        """Set agent memory from dictionary"""
        self.memory = json.dumps(memory)
    
    def get_success_rate(self) -> float:
        """Calculate agent success rate"""
        if self.total_tasks == 0:
            return 0.0
        return (self.successful_tasks / self.total_tasks) * 100
    
    def to_dict(self):
        return {
            "name": self.name,
            "config": self.get_config(),
            "memory_size": len(self.memory) if self.memory else 0,
            "status": self.status,
            "last_activity": self.last_activity.isoformat() if self.last_activity else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "total_tasks": self.total_tasks,
            "successful_tasks": self.successful_tasks,
            "success_rate": self.get_success_rate()
        }

class MarketingStrategy(Base):
    """Marketing strategy model for storing AI-generated strategies"""
    __tablename__ = "marketing_strategies"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    agent_name = Column(String(100), nullable=False)
    strategy_data = Column(Text, nullable=False)  # JSON strategy content
    created_at = Column(DateTime, default=func.now())
    performance_score = Column(Float, nullable=True)
    implementation_status = Column(String(50), default="pending")  # pending, implementing, completed, failed
    
    # Relationships
    product = relationship("Product", back_populates="strategies")
    metrics = relationship("PerformanceMetric", back_populates="strategy")
    
    def get_strategy_data(self) -> Dict[str, Any]:
        """Parse and return strategy data as dictionary"""
        try:
            return json.loads(self.strategy_data) if self.strategy_data else {}
        except json.JSONDecodeError:
            return {}
    
    def set_strategy_data(self, data: Dict[str, Any]):
        """Set strategy data from dictionary"""
        self.strategy_data = json.dumps(data, indent=2)
    
    def to_dict(self):
        return {
            "id": self.id,
            "product_id": self.product_id,
            "agent_name": self.agent_name,
            "strategy_data": self.get_strategy_data(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "performance_score": self.performance_score,
            "implementation_status": self.implementation_status
        }

class ActivityLog(Base):
    """Activity log model for tracking agent actions"""
    __tablename__ = "activity_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    agent_name = Column(String(100), nullable=False)
    action_type = Column(String(50), nullable=False)  # input, processing, output, error, success
    message = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=func.now())
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True)
    duration_ms = Column(Integer, nullable=True)  # Action duration in milliseconds
    metadata = Column(Text, nullable=True)  # JSON metadata
    
    # Relationships
    product = relationship("Product", back_populates="activity_logs")
    
    def get_metadata(self) -> Dict[str, Any]:
        """Parse and return metadata as dictionary"""
        try:
            return json.loads(self.metadata) if self.metadata else {}
        except json.JSONDecodeError:
            return {}
    
    def set_metadata(self, data: Dict[str, Any]):
        """Set metadata from dictionary"""
        self.metadata = json.dumps(data)
    
    def to_dict(self):
        return {
            "id": self.id,
            "agent_name": self.agent_name,
            "action_type": self.action_type,
            "message": self.message,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "product_id": self.product_id,
            "duration_ms": self.duration_ms,
            "metadata": self.get_metadata()
        }

class PerformanceMetric(Base):
    """Performance metrics model for tracking strategy effectiveness"""
    __tablename__ = "performance_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    strategy_id = Column(Integer, ForeignKey("marketing_strategies.id"), nullable=False)
    metric_name = Column(String(100), nullable=False)  # conversion_rate, engagement, revenue, clicks, etc.
    metric_value = Column(Float, nullable=False)
    metric_unit = Column(String(50), nullable=True)  # %, $, count, etc.
    recorded_at = Column(DateTime, default=func.now())
    source = Column(String(100), nullable=True)  # manual, facebook_api, google_analytics, etc.
    
    # Relationships
    strategy = relationship("MarketingStrategy", back_populates="metrics")
    
    def to_dict(self):
        return {
            "id": self.id,
            "strategy_id": self.strategy_id,
            "metric_name": self.metric_name,
            "metric_value": self.metric_value,
            "metric_unit": self.metric_unit,
            "recorded_at": self.recorded_at.isoformat() if self.recorded_at else None,
            "source": self.source
        }

# Database operations

def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

async def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)
    
    # Create default agent profile if not exists
    db = SessionLocal()
    try:
        agent = db.query(AgentProfile).filter(AgentProfile.name == "sales_marketing_agent").first()
        if not agent:
            default_config = {
                "model": settings.DEFAULT_AI_MODEL,
                "max_tokens": 4000,
                "temperature": 0.7,
                "specialization": "sales_and_marketing",
                "learning_enabled": True
            }
            
            agent = AgentProfile(
                name="sales_marketing_agent",
                config=json.dumps(default_config),
                status="idle"
            )
            db.add(agent)
            db.commit()
            
    finally:
        db.close()

if __name__ == "__main__":
    # Create tables
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")