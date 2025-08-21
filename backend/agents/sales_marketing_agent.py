"""
AI Sales & Marketing Agent
Core AI agent for generating comprehensive marketing strategies
"""

import json
import time
from datetime import datetime
from typing import Dict, Any, Optional, List
import logging

from openai import OpenAI
import anthropic

from config.settings import settings
from database.database import SessionLocal, AgentProfile, ActivityLog, MarketingStrategy, Product
from services.ai_service import AIService

logger = logging.getLogger(__name__)

class SalesMarketingAgent:
    """AI Agent specialized in sales and marketing strategy generation"""
    
    def __init__(self, name: str = "sales_marketing_agent"):
        self.name = name
        self.ai_service = AIService()
        self.status = "idle"
        self.memory = {}
        self.load_profile()
    
    def load_profile(self):
        """Load agent profile from database"""
        db = SessionLocal()
        try:
            profile = db.query(AgentProfile).filter(AgentProfile.name == self.name).first()
            if profile:
                self.config = profile.get_config()
                self.memory = profile.get_memory()
                self.status = profile.status
            else:
                # Create default profile
                self.config = {
                    "model": settings.DEFAULT_AI_MODEL,
                    "specialization": "sales_and_marketing",
                    "learning_enabled": True
                }
                self.memory = {}
                self.save_profile()
        finally:
            db.close()
    
    def save_profile(self):
        """Save agent profile to database"""
        db = SessionLocal()
        try:
            profile = db.query(AgentProfile).filter(AgentProfile.name == self.name).first()
            if profile:
                profile.set_config(self.config)
                profile.set_memory(self.memory)
                profile.status = self.status
                profile.last_activity = datetime.now()
            else:
                profile = AgentProfile(
                    name=self.name,
                    status=self.status,
                    last_activity=datetime.now()
                )
                profile.set_config(self.config)
                profile.set_memory(self.memory)
                db.add(profile)
            
            db.commit()
        finally:
            db.close()
    
    def log_activity(self, action_type: str, message: str, product_id: Optional[int] = None, 
                    duration_ms: Optional[int] = None, metadata: Optional[Dict] = None):
        """Log agent activity to database"""
        db = SessionLocal()
        try:
            log = ActivityLog(
                agent_name=self.name,
                action_type=action_type,
                message=message,
                product_id=product_id,
                duration_ms=duration_ms
            )
            if metadata:
                log.set_metadata(metadata)
            
            db.add(log)
            db.commit()
        except Exception as e:
            logger.error(f"Failed to log activity: {e}")
        finally:
            db.close()
    
    def update_status(self, status: str):
        """Update agent status"""
        self.status = status
        self.save_profile()
        logger.info(f"Agent status updated to: {status}")
    
    async def process_product(self, product_description: str, product_name: str = None) -> Dict[str, Any]:
        """
        Main method to process a product description and generate marketing strategy
        """
        start_time = time.time()
        self.update_status("processing")
        
        try:
            # Create product record
            product_id = await self._create_product_record(product_description, product_name)
            
            self.log_activity("input", f"Processing product: {product_description}", product_id)
            
            # Step 1: Product Analysis
            analysis = await self._analyze_product(product_description)
            self.log_activity("analysis", "Completed product analysis", product_id)
            
            # Step 2: Market Research
            market_research = await self._conduct_market_research(product_description, analysis)
            self.log_activity("research", "Completed market research", product_id)
            
            # Step 3: Generate Marketing Strategy
            strategy = await self._generate_marketing_strategy(product_description, analysis, market_research)
            self.log_activity("strategy", "Generated marketing strategy", product_id)
            
            # Step 4: Create Execution Plan
            execution_plan = await self._create_execution_plan(strategy)
            self.log_activity("execution", "Created execution plan", product_id)
            
            # Combine all results
            complete_strategy = {
                "product_analysis": analysis,
                "market_research": market_research,
                "marketing_strategy": strategy,
                "execution_plan": execution_plan,
                "generated_at": datetime.now().isoformat(),
                "agent_name": self.name
            }
            
            # Save strategy to database
            await self._save_strategy(product_id, complete_strategy)
            
            # Update memory with learning
            self._update_memory(product_description, complete_strategy)
            
            duration_ms = int((time.time() - start_time) * 1000)
            self.log_activity("success", "Strategy generation completed successfully", 
                            product_id, duration_ms)
            
            self.update_status("idle")
            return complete_strategy
            
        except Exception as e:
            duration_ms = int((time.time() - start_time) * 1000)
            self.log_activity("error", f"Strategy generation failed: {str(e)}", 
                            product_id if 'product_id' in locals() else None, duration_ms)
            self.update_status("error")
            raise
    
    async def _create_product_record(self, description: str, name: str = None) -> int:
        """Create a product record in the database"""
        db = SessionLocal()
        try:
            if not name:
                # Extract name from description using AI
                name = await self.ai_service.extract_product_name(description)
            
            product = Product(
                name=name,
                description=description,
                status="active"
            )
            db.add(product)
            db.commit()
            db.refresh(product)
            return product.id
        finally:
            db.close()
    
    async def _analyze_product(self, product_description: str) -> Dict[str, Any]:
        """Analyze the product to understand its key features and positioning"""
        
        analysis_prompt = f"""
        Analyze this product description and provide a comprehensive analysis:
        
        Product: {product_description}
        
        Please provide analysis in the following JSON format:
        {{
            "product_name": "extracted or inferred product name",
            "category": "product category (e.g., SaaS, e-commerce, mobile app)",
            "key_features": ["feature1", "feature2", "feature3"],
            "unique_value_propositions": ["uvp1", "uvp2", "uvp3"],
            "target_audience": {{
                "primary": "main target audience",
                "secondary": "secondary audience",
                "demographics": "age, income, role, etc.",
                "pain_points": ["pain1", "pain2", "pain3"]
            }},
            "market_positioning": "how this product should be positioned",
            "competitive_advantages": ["advantage1", "advantage2"],
            "pricing_strategy_hints": "suggested pricing approach"
        }}
        """
        
        return await self.ai_service.generate_structured_response(analysis_prompt)
    
    async def _conduct_market_research(self, product_description: str, analysis: Dict) -> Dict[str, Any]:
        """Conduct market research based on product analysis"""
        
        research_prompt = f"""
        Based on this product analysis, conduct comprehensive market research:
        
        Product: {product_description}
        Analysis: {json.dumps(analysis, indent=2)}
        
        Provide market research in this JSON format:
        {{
            "market_size": {{
                "total_addressable_market": "TAM estimate",
                "serviceable_addressable_market": "SAM estimate",
                "market_growth_rate": "annual growth rate"
            }},
            "competitor_analysis": [
                {{
                    "name": "Competitor 1",
                    "strengths": ["strength1", "strength2"],
                    "weaknesses": ["weakness1", "weakness2"],
                    "market_share": "estimated market share"
                }}
            ],
            "market_trends": ["trend1", "trend2", "trend3"],
            "opportunities": ["opportunity1", "opportunity2"],
            "threats": ["threat1", "threat2"],
            "customer_segments": [
                {{
                    "segment": "segment name",
                    "size": "segment size",
                    "characteristics": "key characteristics",
                    "willingness_to_pay": "price sensitivity"
                }}
            ]
        }}
        """
        
        return await self.ai_service.generate_structured_response(research_prompt)
    
    async def _generate_marketing_strategy(self, product_description: str, 
                                         analysis: Dict, market_research: Dict) -> Dict[str, Any]:
        """Generate comprehensive marketing strategy"""
        
        # Incorporate previous successful strategies from memory
        past_successes = self._get_relevant_memories(product_description)
        
        strategy_prompt = f"""
        Create a comprehensive marketing strategy for this product:
        
        Product: {product_description}
        Analysis: {json.dumps(analysis, indent=2)}
        Market Research: {json.dumps(market_research, indent=2)}
        
        Previous successful patterns: {json.dumps(past_successes, indent=2)}
        
        Generate strategy in this JSON format:
        {{
            "overall_strategy": {{
                "marketing_objectives": ["objective1", "objective2"],
                "key_messages": ["message1", "message2"],
                "brand_positioning": "positioning statement"
            }},
            "channel_strategy": {{
                "digital_marketing": {{
                    "seo": {{
                        "keywords": ["keyword1", "keyword2"],
                        "content_topics": ["topic1", "topic2"],
                        "timeline": "3-6 months"
                    }},
                    "ppc": {{
                        "platforms": ["Google Ads", "Facebook Ads"],
                        "budget_allocation": "suggested budget split",
                        "target_keywords": ["keyword1", "keyword2"]
                    }},
                    "social_media": {{
                        "platforms": ["platform1", "platform2"],
                        "content_strategy": "content approach",
                        "posting_frequency": "posts per week"
                    }},
                    "content_marketing": {{
                        "content_types": ["blog", "video", "infographics"],
                        "topics": ["topic1", "topic2"],
                        "distribution": ["channel1", "channel2"]
                    }}
                }},
                "traditional_marketing": {{
                    "recommended_channels": ["channel1", "channel2"],
                    "budget_estimate": "estimated cost"
                }}
            }},
            "launch_strategy": {{
                "pre_launch": ["activity1", "activity2"],
                "launch": ["activity1", "activity2"],
                "post_launch": ["activity1", "activity2"]
            }},
            "budget_recommendations": {{
                "total_monthly_budget": "suggested amount",
                "allocation": {{
                    "paid_advertising": "percentage",
                    "content_creation": "percentage",
                    "tools_and_software": "percentage",
                    "other": "percentage"
                }}
            }},
            "success_metrics": [
                {{
                    "metric": "metric name",
                    "target": "target value",
                    "timeframe": "measurement period"
                }}
            ]
        }}
        """
        
        return await self.ai_service.generate_structured_response(strategy_prompt)
    
    async def _create_execution_plan(self, strategy: Dict) -> Dict[str, Any]:
        """Create detailed execution plan with step-by-step instructions"""
        
        execution_prompt = f"""
        Create a detailed execution plan based on this marketing strategy:
        
        Strategy: {json.dumps(strategy, indent=2)}
        
        Provide execution plan in this JSON format:
        {{
            "immediate_actions": [
                {{
                    "task": "task description",
                    "priority": "high/medium/low",
                    "estimated_time": "time estimate",
                    "resources_needed": ["resource1", "resource2"],
                    "deliverable": "expected outcome"
                }}
            ],
            "30_day_plan": [
                {{
                    "week": 1,
                    "tasks": ["task1", "task2"],
                    "goals": ["goal1", "goal2"]
                }}
            ],
            "90_day_roadmap": [
                {{
                    "month": 1,
                    "focus": "main focus area",
                    "key_activities": ["activity1", "activity2"],
                    "success_criteria": ["criteria1", "criteria2"]
                }}
            ],
            "implementation_checklist": [
                {{
                    "category": "Setup",
                    "items": [
                        {{
                            "task": "task description",
                            "completed": false,
                            "notes": "implementation notes"
                        }}
                    ]
                }}
            ],
            "tools_and_resources": [
                {{
                    "category": "Analytics",
                    "tools": [
                        {{
                            "name": "tool name",
                            "purpose": "what it's used for",
                            "cost": "pricing info",
                            "setup_difficulty": "easy/medium/hard"
                        }}
                    ]
                }}
            ]
        }}
        """
        
        return await self.ai_service.generate_structured_response(execution_prompt)
    
    async def _save_strategy(self, product_id: int, strategy: Dict[str, Any]):
        """Save the generated strategy to database"""
        db = SessionLocal()
        try:
            strategy_record = MarketingStrategy(
                product_id=product_id,
                agent_name=self.name,
                implementation_status="pending"
            )
            strategy_record.set_strategy_data(strategy)
            
            db.add(strategy_record)
            db.commit()
        finally:
            db.close()
    
    def _update_memory(self, product_description: str, strategy: Dict[str, Any]):
        """Update agent memory with successful patterns"""
        if "successful_patterns" not in self.memory:
            self.memory["successful_patterns"] = []
        
        # Extract key patterns for learning
        pattern = {
            "product_type": strategy.get("product_analysis", {}).get("category"),
            "target_audience": strategy.get("product_analysis", {}).get("target_audience", {}).get("primary"),
            "successful_channels": list(strategy.get("marketing_strategy", {}).get("channel_strategy", {}).keys()),
            "timestamp": datetime.now().isoformat()
        }
        
        self.memory["successful_patterns"].append(pattern)
        
        # Keep only recent patterns (memory limit)
        if len(self.memory["successful_patterns"]) > 50:
            self.memory["successful_patterns"] = self.memory["successful_patterns"][-50:]
        
        self.save_profile()
    
    def _get_relevant_memories(self, product_description: str) -> List[Dict]:
        """Get relevant past successful patterns from memory"""
        if "successful_patterns" not in self.memory:
            return []
        
        # Simple relevance matching - could be enhanced with embeddings
        relevant = []
        for pattern in self.memory["successful_patterns"]:
            # Basic keyword matching
            if any(word in product_description.lower() for word in 
                   pattern.get("product_type", "").lower().split()):
                relevant.append(pattern)
        
        return relevant[-5:]  # Return last 5 relevant patterns
    
    def get_status(self) -> Dict[str, Any]:
        """Get current agent status and metrics"""
        db = SessionLocal()
        try:
            profile = db.query(AgentProfile).filter(AgentProfile.name == self.name).first()
            
            recent_logs = db.query(ActivityLog).filter(
                ActivityLog.agent_name == self.name
            ).order_by(ActivityLog.timestamp.desc()).limit(10).all()
            
            return {
                "name": self.name,
                "status": self.status,
                "config": self.config,
                "memory_size": len(str(self.memory)),
                "total_tasks": profile.total_tasks if profile else 0,
                "successful_tasks": profile.successful_tasks if profile else 0,
                "success_rate": profile.get_success_rate() if profile else 0,
                "last_activity": profile.last_activity.isoformat() if profile and profile.last_activity else None,
                "recent_activity": [log.to_dict() for log in recent_logs]
            }
        finally:
            db.close()
    
    def get_memory_snapshot(self) -> Dict[str, Any]:
        """Get current memory state"""
        return {
            "memory_size": len(str(self.memory)),
            "successful_patterns_count": len(self.memory.get("successful_patterns", [])),
            "memory_content": self.memory
        }
    
    def reset_memory(self):
        """Reset agent memory"""
        self.memory = {}
        self.save_profile()
        self.log_activity("reset", "Agent memory reset")
    
    def reset_agent(self):
        """Full agent reset"""
        self.memory = {}
        self.status = "idle"
        self.save_profile()
        self.log_activity("reset", "Full agent reset performed")