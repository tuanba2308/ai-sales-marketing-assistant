"""
FastAPI routes for AI Sales & Marketing Assistant
Provides REST API endpoints for the frontend application
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime, timedelta

from database.database import get_db, Product, MarketingStrategy, ActivityLog, PerformanceMetric, AgentProfile
from agents.sales_marketing_agent import SalesMarketingAgent
from services.websocket_manager import websocket_manager
from api.models import (
    ProductInput, ProductResponse, StrategyResponse, 
    AgentStatusResponse, ActivityLogResponse, PerformanceMetricInput
)

logger = logging.getLogger(__name__)
router = APIRouter()

# Initialize agent
agent = SalesMarketingAgent()

# Product endpoints
@router.post("/products", response_model=ProductResponse)
async def create_product(
    product_input: ProductInput,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Create a new product and generate marketing strategy"""
    try:
        # Start strategy generation in background
        background_tasks.add_task(
            generate_strategy_background,
            product_input.description,
            product_input.name
        )
        
        # Create product record immediately
        product = Product(
            name=product_input.name or "Unnamed Product",
            description=product_input.description,
            category=product_input.category,
            status="active"
        )
        db.add(product)
        db.commit()
        db.refresh(product)
        
        return ProductResponse(
            id=product.id,
            name=product.name,
            description=product.description,
            category=product.category,
            status=product.status,
            created_at=product.created_at,
            message="Product created. Strategy generation in progress..."
        )
        
    except Exception as e:
        logger.error(f"Error creating product: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/products", response_model=List[ProductResponse])
async def get_products(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get list of products with optional filtering"""
    try:
        query = db.query(Product)
        
        if status:
            query = query.filter(Product.status == status)
        
        products = query.offset(skip).limit(limit).all()
        
        return [
            ProductResponse(
                id=p.id,
                name=p.name,
                description=p.description,
                category=p.category,
                status=p.status,
                created_at=p.created_at
            )
            for p in products
        ]
        
    except Exception as e:
        logger.error(f"Error fetching products: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(product_id: int, db: Session = Depends(get_db)):
    """Get specific product by ID"""
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        
        return ProductResponse(
            id=product.id,
            name=product.name,
            description=product.description,
            category=product.category,
            status=product.status,
            created_at=product.created_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching product {product_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Strategy endpoints
@router.post("/strategies/generate")
async def generate_strategy(
    product_input: ProductInput,
    background_tasks: BackgroundTasks
):
    """Generate marketing strategy for a product description"""
    try:
        # Start generation in background
        background_tasks.add_task(
            generate_strategy_background,
            product_input.description,
            product_input.name
        )
        
        return {
            "message": "Strategy generation started",
            "status": "processing",
            "estimated_time": "2-3 minutes"
        }
        
    except Exception as e:
        logger.error(f"Error starting strategy generation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/strategies", response_model=List[StrategyResponse])
async def get_strategies(
    product_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get marketing strategies with optional product filtering"""
    try:
        query = db.query(MarketingStrategy)
        
        if product_id:
            query = query.filter(MarketingStrategy.product_id == product_id)
        
        strategies = query.order_by(MarketingStrategy.created_at.desc()).offset(skip).limit(limit).all()
        
        return [
            StrategyResponse(
                id=s.id,
                product_id=s.product_id,
                agent_name=s.agent_name,
                strategy_data=s.get_strategy_data(),
                created_at=s.created_at,
                performance_score=s.performance_score,
                implementation_status=s.implementation_status
            )
            for s in strategies
        ]
        
    except Exception as e:
        logger.error(f"Error fetching strategies: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/strategies/{strategy_id}", response_model=StrategyResponse)
async def get_strategy(strategy_id: int, db: Session = Depends(get_db)):
    """Get specific strategy by ID"""
    try:
        strategy = db.query(MarketingStrategy).filter(MarketingStrategy.id == strategy_id).first()
        if not strategy:
            raise HTTPException(status_code=404, detail="Strategy not found")
        
        return StrategyResponse(
            id=strategy.id,
            product_id=strategy.product_id,
            agent_name=strategy.agent_name,
            strategy_data=strategy.get_strategy_data(),
            created_at=strategy.created_at,
            performance_score=strategy.performance_score,
            implementation_status=strategy.implementation_status
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching strategy {strategy_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Agent endpoints
@router.get("/agent/status", response_model=AgentStatusResponse)
async def get_agent_status():
    """Get current agent status and metrics"""
    try:
        status = agent.get_status()
        return AgentStatusResponse(**status)
        
    except Exception as e:
        logger.error(f"Error getting agent status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/agent/memory")
async def get_agent_memory():
    """Get agent memory snapshot"""
    try:
        return agent.get_memory_snapshot()
        
    except Exception as e:
        logger.error(f"Error getting agent memory: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/agent/reset")
async def reset_agent():
    """Reset agent state and memory"""
    try:
        agent.reset_agent()
        
        # Notify WebSocket clients
        await websocket_manager.send_agent_status_update(
            agent.name,
            agent.get_status()
        )
        
        return {"message": "Agent reset successfully"}
        
    except Exception as e:
        logger.error(f"Error resetting agent: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/agent/reset-memory")
async def reset_agent_memory():
    """Reset only agent memory"""
    try:
        agent.reset_memory()
        
        return {"message": "Agent memory reset successfully"}
        
    except Exception as e:
        logger.error(f"Error resetting agent memory: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Activity log endpoints
@router.get("/activity-logs", response_model=List[ActivityLogResponse])
async def get_activity_logs(
    agent_name: Optional[str] = None,
    action_type: Optional[str] = None,
    product_id: Optional[int] = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get activity logs with optional filtering"""
    try:
        query = db.query(ActivityLog)
        
        if agent_name:
            query = query.filter(ActivityLog.agent_name == agent_name)
        if action_type:
            query = query.filter(ActivityLog.action_type == action_type)
        if product_id:
            query = query.filter(ActivityLog.product_id == product_id)
        
        logs = query.order_by(ActivityLog.timestamp.desc()).limit(limit).all()
        
        return [
            ActivityLogResponse(
                id=log.id,
                agent_name=log.agent_name,
                action_type=log.action_type,
                message=log.message,
                timestamp=log.timestamp,
                product_id=log.product_id,
                duration_ms=log.duration_ms,
                metadata=log.get_metadata()
            )
            for log in logs
        ]
        
    except Exception as e:
        logger.error(f"Error fetching activity logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Performance metrics endpoints
@router.post("/performance-metrics")
async def add_performance_metric(
    metric: PerformanceMetricInput,
    db: Session = Depends(get_db)
):
    """Add a performance metric for a strategy"""
    try:
        # Verify strategy exists
        strategy = db.query(MarketingStrategy).filter(MarketingStrategy.id == metric.strategy_id).first()
        if not strategy:
            raise HTTPException(status_code=404, detail="Strategy not found")
        
        perf_metric = PerformanceMetric(
            strategy_id=metric.strategy_id,
            metric_name=metric.metric_name,
            metric_value=metric.metric_value,
            metric_unit=metric.metric_unit,
            source=metric.source
        )
        
        db.add(perf_metric)
        db.commit()
        
        # Notify WebSocket clients
        await websocket_manager.send_performance_update({
            "strategy_id": metric.strategy_id,
            "metric_name": metric.metric_name,
            "metric_value": metric.metric_value
        })
        
        return {"message": "Performance metric added successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding performance metric: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/performance-metrics/{strategy_id}")
async def get_performance_metrics(strategy_id: int, db: Session = Depends(get_db)):
    """Get performance metrics for a strategy"""
    try:
        metrics = db.query(PerformanceMetric).filter(
            PerformanceMetric.strategy_id == strategy_id
        ).order_by(PerformanceMetric.recorded_at.desc()).all()
        
        return [metric.to_dict() for metric in metrics]
        
    except Exception as e:
        logger.error(f"Error fetching performance metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Analytics endpoints
@router.get("/analytics/dashboard")
async def get_dashboard_analytics(db: Session = Depends(get_db)):
    """Get dashboard analytics data"""
    try:
        # Product statistics
        total_products = db.query(Product).count()
        active_products = db.query(Product).filter(Product.status == "active").count()
        
        # Strategy statistics
        total_strategies = db.query(MarketingStrategy).count()
        completed_strategies = db.query(MarketingStrategy).filter(
            MarketingStrategy.implementation_status == "completed"
        ).count()
        
        # Recent activity (last 7 days)
        week_ago = datetime.now() - timedelta(days=7)
        recent_activity = db.query(ActivityLog).filter(
            ActivityLog.timestamp >= week_ago
        ).count()
        
        # Agent performance
        agent_stats = agent.get_status()
        
        return {
            "products": {
                "total": total_products,
                "active": active_products
            },
            "strategies": {
                "total": total_strategies,
                "completed": completed_strategies,
                "success_rate": (completed_strategies / total_strategies * 100) if total_strategies > 0 else 0
            },
            "activity": {
                "recent_actions": recent_activity,
                "agent_status": agent_stats["status"],
                "agent_success_rate": agent_stats["success_rate"]
            },
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error generating dashboard analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# WebSocket status endpoint
@router.get("/websocket/status")
async def get_websocket_status():
    """Get WebSocket connection status"""
    return {
        "active_connections": websocket_manager.get_connection_count(),
        "connected_clients": websocket_manager.get_connected_clients()
    }

# Background task functions
async def generate_strategy_background(description: str, name: Optional[str] = None):
    """Background task for strategy generation"""
    try:
        # Notify start
        await websocket_manager.send_agent_status_update(
            agent.name,
            {"status": "processing", "current_task": "Generating marketing strategy"}
        )
        
        # Generate strategy
        strategy = await agent.process_product(description, name)
        
        # Notify completion
        await websocket_manager.send_strategy_generated(strategy)
        await websocket_manager.send_agent_status_update(
            agent.name,
            agent.get_status()
        )
        
        logger.info(f"Strategy generated successfully for: {description}")
        
    except Exception as e:
        logger.error(f"Background strategy generation failed: {e}")
        await websocket_manager.send_error_notification({
            "error": "Strategy generation failed",
            "details": str(e)
        })