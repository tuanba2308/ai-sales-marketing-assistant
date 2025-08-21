# API Reference

Complete API documentation for the AI Sales & Marketing Assistant backend.

## 🔗 Base URL

- **Development:** `http://localhost:8000/api/v1`
- **Production:** `https://your-domain.com/api/v1`

## 🔐 Authentication

Currently, the API does not require authentication for development. In production, implement JWT tokens or API keys.

## 📊 Response Format

All API responses follow this structure:

```json
{
  "success": true,
  "data": {},
  "message": "Operation successful",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

Error responses:
```json
{
  "success": false,
  "error": "Error message",
  "details": "Detailed error information",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

## 🎯 Endpoints

### Health Check

#### GET `/health`
Check API health status.

**Response:**
```json
{
  "status": "healthy",
  "service": "AI Sales & Marketing Assistant",
  "version": "1.0.0"
}
```

---

### Products

#### POST `/products`
Create a new product and optionally generate strategy.

**Request Body:**
```json
{
  "name": "AI Project Manager",
  "description": "AI-powered project management tool for remote teams",
  "category": "SaaS"
}
```

**Response:**
```json
{
  "id": 1,
  "name": "AI Project Manager",
  "description": "AI-powered project management tool for remote teams",
  "category": "SaaS",
  "status": "active",
  "created_at": "2024-01-01T00:00:00Z",
  "message": "Product created. Strategy generation in progress..."
}
```

#### GET `/products`
Get list of products with optional filtering.

**Query Parameters:**
- `skip` (int): Number of records to skip (default: 0)
- `limit` (int): Maximum records to return (default: 100)
- `status` (string): Filter by status (active, paused, archived)

**Response:**
```json
[
  {
    "id": 1,
    "name": "AI Project Manager",
    "description": "AI-powered project management tool",
    "category": "SaaS",
    "status": "active",
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

#### GET `/products/{product_id}`
Get specific product by ID.

**Response:**
```json
{
  "id": 1,
  "name": "AI Project Manager",
  "description": "AI-powered project management tool for remote teams",
  "category": "SaaS",
  "status": "active",
  "created_at": "2024-01-01T00:00:00Z"
}
```

---

### Marketing Strategies

#### POST `/strategies/generate`
Generate marketing strategy for a product.

**Request Body:**
```json
{
  "name": "AI Project Manager",
  "description": "AI-powered project management tool for remote teams",
  "category": "SaaS"
}
```

**Response:**
```json
{
  "message": "Strategy generation started",
  "status": "processing",
  "estimated_time": "2-3 minutes"
}
```

#### GET `/strategies`
Get marketing strategies with optional filtering.

**Query Parameters:**
- `product_id` (int): Filter by product ID
- `skip` (int): Number of records to skip
- `limit` (int): Maximum records to return

**Response:**
```json
[
  {
    "id": 1,
    "product_id": 1,
    "agent_name": "sales_marketing_agent",
    "strategy_data": {
      "product_analysis": {...},
      "market_research": {...},
      "marketing_strategy": {...},
      "execution_plan": {...}
    },
    "created_at": "2024-01-01T00:00:00Z",
    "performance_score": null,
    "implementation_status": "pending"
  }
]
```

#### GET `/strategies/{strategy_id}`
Get specific strategy by ID.

**Response:**
```json
{
  "id": 1,
  "product_id": 1,
  "agent_name": "sales_marketing_agent",
  "strategy_data": {
    "product_analysis": {
      "product_name": "AI Project Manager",
      "category": "SaaS",
      "key_features": ["AI automation", "Team collaboration", "Task tracking"],
      "unique_value_propositions": ["AI-powered insights", "Remote team focus"],
      "target_audience": {
        "primary": "Remote team managers",
        "secondary": "Small to medium businesses",
        "demographics": "25-45 years, tech-savvy professionals",
        "pain_points": ["Team coordination", "Task management", "Productivity tracking"]
      }
    },
    "market_research": {
      "market_size": {
        "total_addressable_market": "$10B project management software",
        "serviceable_addressable_market": "$2B AI-powered tools",
        "market_growth_rate": "15% annually"
      },
      "competitor_analysis": [
        {
          "name": "Monday.com",
          "strengths": ["User-friendly", "Customizable"],
          "weaknesses": ["Limited AI features", "Expensive"],
          "market_share": "8%"
        }
      ]
    },
    "marketing_strategy": {
      "overall_strategy": {
        "marketing_objectives": ["Acquire 1000 users in 6 months", "Build brand awareness"],
        "key_messages": ["AI that works for your team", "Remote work made simple"],
        "brand_positioning": "The intelligent project manager for remote teams"
      },
      "channel_strategy": {
        "digital_marketing": {
          "seo": {
            "keywords": ["AI project management", "remote team tools"],
            "content_topics": ["Remote work tips", "AI productivity"],
            "timeline": "3-6 months"
          },
          "ppc": {
            "platforms": ["Google Ads", "LinkedIn Ads"],
            "budget_allocation": "60% Google, 40% LinkedIn",
            "target_keywords": ["project management software", "team collaboration"]
          }
        }
      }
    },
    "execution_plan": {
      "immediate_actions": [
        {
          "task": "Set up Google Analytics and tracking",
          "priority": "high",
          "estimated_time": "2 hours",
          "resources_needed": ["Developer", "Google Analytics account"],
          "deliverable": "Analytics dashboard"
        }
      ],
      "30_day_plan": [
        {
          "week": 1,
          "tasks": ["Set up tracking", "Create landing pages"],
          "goals": ["Analytics ready", "Landing page live"]
        }
      ]
    }
  },
  "created_at": "2024-01-01T00:00:00Z",
  "performance_score": null,
  "implementation_status": "pending"
}
```

---

### AI Agent

#### GET `/agent/status`
Get current AI agent status and performance metrics.

**Response:**
```json
{
  "name": "sales_marketing_agent",
  "status": "idle",
  "config": {
    "model": "gpt-4",
    "specialization": "sales_and_marketing",
    "learning_enabled": true
  },
  "memory_size": 1024,
  "total_tasks": 15,
  "successful_tasks": 14,
  "success_rate": 93.3,
  "last_activity": "2024-01-01T00:00:00Z",
  "recent_activity": [
    {
      "id": 1,
      "action_type": "success",
      "message": "Strategy generation completed successfully",
      "timestamp": "2024-01-01T00:00:00Z",
      "duration_ms": 45000
    }
  ]
}
```

#### GET `/agent/memory`
Get agent memory snapshot.

**Response:**
```json
{
  "memory_size": 1024,
  "successful_patterns_count": 5,
  "memory_content": {
    "successful_patterns": [
      {
        "product_type": "SaaS",
        "target_audience": "Remote teams",
        "successful_channels": ["google_ads", "linkedin", "content_marketing"],
        "timestamp": "2024-01-01T00:00:00Z"
      }
    ]
  }
}
```

#### POST `/agent/reset`
Reset agent state and memory.

**Response:**
```json
{
  "message": "Agent reset successfully"
}
```

#### POST `/agent/reset-memory`
Reset only agent memory.

**Response:**
```json
{
  "message": "Agent memory reset successfully"
}
```

---

### Activity Logs

#### GET `/activity-logs`
Get activity logs with optional filtering.

**Query Parameters:**
- `agent_name` (string): Filter by agent name
- `action_type` (string): Filter by action type (input, processing, output, error, success)
- `product_id` (int): Filter by product ID
- `limit` (int): Maximum records to return

**Response:**
```json
[
  {
    "id": 1,
    "agent_name": "sales_marketing_agent",
    "action_type": "success",
    "message": "Strategy generation completed successfully",
    "timestamp": "2024-01-01T00:00:00Z",
    "product_id": 1,
    "duration_ms": 45000,
    "metadata": {
      "model_used": "gpt-4",
      "tokens_consumed": 3500
    }
  }
]
```

---

### Performance Metrics

#### POST `/performance-metrics`
Add performance metric for a strategy.

**Request Body:**
```json
{
  "strategy_id": 1,
  "metric_name": "conversion_rate",
  "metric_value": 3.5,
  "metric_unit": "%",
  "source": "google_analytics"
}
```

**Response:**
```json
{
  "message": "Performance metric added successfully"
}
```

#### GET `/performance-metrics/{strategy_id}`
Get performance metrics for a strategy.

**Response:**
```json
[
  {
    "id": 1,
    "strategy_id": 1,
    "metric_name": "conversion_rate",
    "metric_value": 3.5,
    "metric_unit": "%",
    "recorded_at": "2024-01-01T00:00:00Z",
    "source": "google_analytics"
  }
]
```

---

### Analytics

#### GET `/analytics/dashboard`
Get dashboard analytics data.

**Response:**
```json
{
  "products": {
    "total": 10,
    "active": 8
  },
  "strategies": {
    "total": 15,
    "completed": 12,
    "success_rate": 80.0
  },
  "activity": {
    "recent_actions": 25,
    "agent_status": "idle",
    "agent_success_rate": 93.3
  },
  "generated_at": "2024-01-01T00:00:00Z"
}
```

---

### WebSocket

#### GET `/websocket/status`
Get WebSocket connection status.

**Response:**
```json
{
  "active_connections": 3,
  "connected_clients": ["client_1", "client_2", "client_3"]
}
```

## 🔌 WebSocket Events

### Connection
Connect to: `ws://localhost:8000/ws/{client_id}`

### Message Types

**Agent Status Updates:**
```json
{
  "type": "agent_status_update",
  "agent_name": "sales_marketing_agent",
  "status": {
    "status": "processing",
    "current_task": "Generating marketing strategy"
  },
  "timestamp": "2024-01-01T00:00:00Z"
}
```

**Activity Log Updates:**
```json
{
  "type": "activity_log_update",
  "agent_name": "sales_marketing_agent",
  "log_entry": {
    "action_type": "success",
    "message": "Strategy completed",
    "timestamp": "2024-01-01T00:00:00Z"
  }
}
```

**Strategy Generated:**
```json
{
  "type": "strategy_generated",
  "strategy": {
    "product_analysis": {...},
    "marketing_strategy": {...}
  }
}
```

## 🚨 Error Codes

| Code | Description |
|------|-------------|
| 400 | Bad Request - Invalid input data |
| 404 | Not Found - Resource doesn't exist |
| 422 | Validation Error - Input validation failed |
| 500 | Internal Server Error - Server-side error |
| 503 | Service Unavailable - AI service temporarily unavailable |

## 📚 Examples

### Complete Strategy Generation Flow

1. **Create Product:**
```bash
curl -X POST http://localhost:8000/api/v1/products \
  -H "Content-Type: application/json" \
  -d '{
    "name": "AI Fitness App",
    "description": "AI-powered personal fitness coach mobile app",
    "category": "Mobile App"
  }'
```

2. **Check Agent Status:**
```bash
curl http://localhost:8000/api/v1/agent/status
```

3. **Get Generated Strategy:**
```bash
curl http://localhost:8000/api/v1/strategies?product_id=1
```

4. **Add Performance Metric:**
```bash
curl -X POST http://localhost:8000/api/v1/performance-metrics \
  -H "Content-Type: application/json" \
  -d '{
    "strategy_id": 1,
    "metric_name": "user_acquisition_cost",
    "metric_value": 15.50,
    "metric_unit": "$",
    "source": "facebook_ads"
  }'
```

## 📱 SDKs and Libraries

### Python SDK
```python
from ai_assistant_client import AIAssistantClient

client = AIAssistantClient("http://localhost:8000")
strategy = client.generate_strategy("AI-powered chatbot for customer service")
```

### JavaScript SDK
```javascript
import { AIAssistantClient } from 'ai-assistant-js';

const client = new AIAssistantClient('http://localhost:8000');
const strategy = await client.generateStrategy('E-commerce platform for handmade goods');
```

## 🔄 Rate Limits

- **Strategy Generation:** 10 requests per minute per IP
- **Other Endpoints:** 100 requests per minute per IP
- **WebSocket Connections:** 5 concurrent connections per IP

## 📝 Changelog

### v1.0.0
- Initial API release
- Product and strategy management
- AI agent integration
- WebSocket real-time updates
- Performance metrics tracking