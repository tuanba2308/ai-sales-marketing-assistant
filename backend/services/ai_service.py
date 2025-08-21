"""
AI Service for interacting with OpenAI and Anthropic APIs
Handles all AI model interactions and response parsing
"""

import json
import logging
from typing import Dict, Any, Optional
import asyncio

from openai import OpenAI
import anthropic

from config.settings import settings

logger = logging.getLogger(__name__)

class AIService:
    """Service for AI model interactions"""
    
    def __init__(self):
        self.openai_client = None
        self.anthropic_client = None
        
        # Initialize clients based on available API keys
        if settings.OPENAI_API_KEY:
            self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
        if settings.ANTHROPIC_API_KEY:
            self.anthropic_client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    
    async def generate_structured_response(self, prompt: str, model: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate structured JSON response from AI model
        Falls back to different models if primary fails
        """
        model = model or settings.DEFAULT_AI_MODEL
        
        try:
            if model.startswith("gpt") and self.openai_client:
                return await self._generate_openai_response(prompt, model)
            elif model.startswith("claude") and self.anthropic_client:
                return await self._generate_anthropic_response(prompt, model)
            else:
                # Fallback to available client
                if self.openai_client:
                    return await self._generate_openai_response(prompt, "gpt-4")
                elif self.anthropic_client:
                    return await self._generate_anthropic_response(prompt, "claude-3-sonnet-20240229")
                else:
                    raise ValueError("No AI clients available")
                    
        except Exception as e:
            logger.error(f"AI generation failed with {model}: {e}")
            # Try fallback
            try:
                if self.openai_client and not model.startswith("gpt"):
                    return await self._generate_openai_response(prompt, "gpt-4")
                elif self.anthropic_client and not model.startswith("claude"):
                    return await self._generate_anthropic_response(prompt, "claude-3-sonnet-20240229")
            except Exception as fallback_error:
                logger.error(f"Fallback AI generation also failed: {fallback_error}")
            
            raise e
    
    async def _generate_openai_response(self, prompt: str, model: str) -> Dict[str, Any]:
        """Generate response using OpenAI"""
        
        system_prompt = """You are an expert AI sales and marketing strategist. 
        You provide comprehensive, actionable marketing strategies based on product descriptions.
        Always respond with valid JSON format as requested.
        Be specific, practical, and include concrete numbers and timelines where possible.
        Base your recommendations on current best practices and proven marketing strategies."""
        
        try:
            response = await asyncio.to_thread(
                self.openai_client.chat.completions.create,
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                max_tokens=4000,
                temperature=0.7
            )
            
            content = response.choices[0].message.content
            return json.loads(content)
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse OpenAI JSON response: {e}")
            logger.error(f"Raw response: {content}")
            raise ValueError("Invalid JSON response from OpenAI")
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise
    
    async def _generate_anthropic_response(self, prompt: str, model: str) -> Dict[str, Any]:
        """Generate response using Anthropic Claude"""
        
        system_prompt = """You are an expert AI sales and marketing strategist. 
        You provide comprehensive, actionable marketing strategies based on product descriptions.
        Always respond with valid JSON format as requested.
        Be specific, practical, and include concrete numbers and timelines where possible.
        Base your recommendations on current best practices and proven marketing strategies."""
        
        full_prompt = f"{system_prompt}\n\n{prompt}\n\nPlease respond with valid JSON only."
        
        try:
            response = await asyncio.to_thread(
                self.anthropic_client.messages.create,
                model=model,
                max_tokens=4000,
                temperature=0.7,
                messages=[
                    {"role": "user", "content": full_prompt}
                ]
            )
            
            content = response.content[0].text
            
            # Extract JSON from response (Claude sometimes adds text around JSON)
            json_start = content.find('{')
            json_end = content.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_content = content[json_start:json_end]
                return json.loads(json_content)
            else:
                raise ValueError("No JSON found in Claude response")
                
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Claude JSON response: {e}")
            logger.error(f"Raw response: {content}")
            raise ValueError("Invalid JSON response from Claude")
        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            raise
    
    async def extract_product_name(self, description: str) -> str:
        """Extract or generate a product name from description"""
        
        prompt = f"""
        Extract or generate a concise product name from this description:
        
        Description: {description}
        
        Return a JSON object with the product name:
        {{
            "product_name": "extracted or generated name (max 5 words)"
        }}
        """
        
        try:
            response = await self.generate_structured_response(prompt)
            return response.get("product_name", "Unnamed Product")
        except Exception:
            # Fallback to simple extraction
            words = description.split()[:3]
            return " ".join(words).title()
    
    async def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment of text (useful for feedback analysis)"""
        
        prompt = f"""
        Analyze the sentiment and key themes in this text:
        
        Text: {text}
        
        Return analysis in JSON format:
        {{
            "sentiment": "positive/negative/neutral",
            "confidence": 0.0-1.0,
            "key_themes": ["theme1", "theme2"],
            "emotional_tone": "description of emotional tone",
            "actionable_insights": ["insight1", "insight2"]
        }}
        """
        
        return await self.generate_structured_response(prompt)
    
    async def generate_content_ideas(self, strategy: Dict[str, Any]) -> Dict[str, Any]:
        """Generate specific content ideas based on strategy"""
        
        prompt = f"""
        Based on this marketing strategy, generate specific content ideas:
        
        Strategy: {json.dumps(strategy, indent=2)}
        
        Generate content ideas in JSON format:
        {{
            "blog_posts": [
                {{
                    "title": "blog post title",
                    "outline": ["point1", "point2", "point3"],
                    "target_keywords": ["keyword1", "keyword2"],
                    "estimated_word_count": 1500
                }}
            ],
            "social_media_posts": [
                {{
                    "platform": "platform name",
                    "content": "post content",
                    "hashtags": ["hashtag1", "hashtag2"],
                    "best_posting_time": "suggested time"
                }}
            ],
            "email_campaigns": [
                {{
                    "subject": "email subject",
                    "content_outline": ["section1", "section2"],
                    "target_audience": "audience segment",
                    "call_to_action": "CTA text"
                }}
            ],
            "video_content": [
                {{
                    "title": "video title",
                    "duration": "suggested duration",
                    "script_outline": ["intro", "main points", "conclusion"],
                    "platform": "YouTube/TikTok/Instagram"
                }}
            ]
        }}
        """
        
        return await self.generate_structured_response(prompt)
    
    def get_available_models(self) -> Dict[str, List[str]]:
        """Get list of available AI models"""
        models = {}
        
        if self.openai_client:
            models["openai"] = ["gpt-4", "gpt-4-turbo", "gpt-3.5-turbo"]
        
        if self.anthropic_client:
            models["anthropic"] = ["claude-3-opus-20240229", "claude-3-sonnet-20240229", "claude-3-haiku-20240307"]
        
        return models
    
    async def test_connection(self) -> Dict[str, bool]:
        """Test AI service connections"""
        results = {}
        
        if self.openai_client:
            try:
                await asyncio.to_thread(
                    self.openai_client.chat.completions.create,
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": "Test"}],
                    max_tokens=10
                )
                results["openai"] = True
            except Exception:
                results["openai"] = False
        
        if self.anthropic_client:
            try:
                await asyncio.to_thread(
                    self.anthropic_client.messages.create,
                    model="claude-3-haiku-20240307",
                    max_tokens=10,
                    messages=[{"role": "user", "content": "Test"}]
                )
                results["anthropic"] = True
            except Exception:
                results["anthropic"] = False
        
        return results