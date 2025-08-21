# 🚀 Deployment Guide

Deploy your AI Sales & Marketing Assistant to production environments.

## Quick Deploy

### 1-Minute Setup
```bash
# Clone and deploy
git clone https://github.com/yourusername/ai-sales-marketing-assistant.git
cd ai-sales-marketing-assistant
cp .env.example .env
# Add your OpenAI API key to .env
docker-compose up -d
```

### Production Checklist
- ✅ Set strong `SECRET_KEY` in production
- ✅ Use PostgreSQL instead of SQLite for scale
- ✅ Enable HTTPS with SSL certificates
- ✅ Set up monitoring and logging
- ✅ Configure backup strategy

## 🏗️ Deployment Options

### Option 1: Docker Compose (Recommended)
**Best for:** VPS, dedicated servers, simple production deployments

```bash
# Production docker-compose
docker-compose -f docker-compose.prod.yml up -d
```

**Features:**
- Nginx reverse proxy with SSL
- Redis caching
- Automatic container restarts
- Health checks

### Option 2: Kubernetes
**Best for:** Enterprise, auto-scaling, high availability

```bash
kubectl apply -f k8s/
```

### Option 3: Cloud Platforms

#### Vercel + Railway
- **Frontend:** Deploy to Vercel
- **Backend:** Deploy to Railway
- **Database:** Railway PostgreSQL

#### AWS
- **Frontend:** S3 + CloudFront
- **Backend:** ECS or Lambda
- **Database:** RDS PostgreSQL

#### DigitalOcean
- **App Platform:** Auto-deploy from Git
- **Database:** Managed PostgreSQL
- **Monitoring:** Built-in metrics

## 🔧 Production Configuration

### Environment Variables (.env.production)
```bash
# Production settings
NODE_ENV=production
DATABASE_URL=postgresql://user:pass@host:5432/db
REDIS_URL=redis://redis:6379

# API URLs
NEXT_PUBLIC_API_URL=https://your-domain.com
NEXT_PUBLIC_WS_URL=wss://your-domain.com

# Security
SECRET_KEY=your-super-secure-secret-key-here
CORS_ORIGINS=https://your-domain.com

# SSL
SSL_CERT_PATH=/etc/ssl/certs/fullchain.pem
SSL_KEY_PATH=/etc/ssl/private/privkey.pem

# Monitoring
SENTRY_DSN=your-sentry-dsn
```

### Database Migration
```bash
# Switch to PostgreSQL for production
pip install psycopg2-binary
export DATABASE_URL=postgresql://user:pass@host:5432/db
python -c "from database.database import init_db; import asyncio; asyncio.run(init_db())"
```

## 🌐 Domain & SSL Setup

### 1. Domain Configuration
```bash
# DNS Records
A    @           your-server-ip
A    api         your-server-ip  
CNAME www        your-domain.com
```

### 2. SSL Certificate (Let's Encrypt)
```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d your-domain.com -d www.your-domain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

### 3. Nginx Configuration
```nginx
# /etc/nginx/sites-available/ai-assistant
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com www.your-domain.com;
    
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
    
    # Frontend
    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    # Backend API
    location /api/ {
        proxy_pass http://localhost:8000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    # WebSocket
    location /ws/ {
        proxy_pass http://localhost:8000/ws/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

## 📊 Performance Optimization

### Backend Optimization
```python
# production settings
WORKERS = 4  # CPU cores
MAX_CONNECTIONS = 1000
REDIS_CACHE = True
AI_CACHE_TTL = 3600  # Cache AI responses
```

### Frontend Optimization
```javascript
// next.config.js production
module.exports = {
  compress: true,
  poweredByHeader: false,
  generateEtags: false,
  images: {
    domains: ['your-domain.com'],
    formats: ['image/webp', 'image/avif'],
  },
}
```

### Database Optimization
```sql
-- PostgreSQL optimizations
CREATE INDEX idx_strategies_product_id ON marketing_strategies(product_id);
CREATE INDEX idx_logs_timestamp ON activity_logs(timestamp);
CREATE INDEX idx_metrics_strategy_id ON performance_metrics(strategy_id);
```

## 🔍 Monitoring & Logging

### Application Monitoring
```python
# Add to main.py
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[FastApiIntegration()],
    traces_sample_rate=1.0,
)
```

### Log Aggregation
```yaml
# docker-compose.logging.yml
version: '3.8'
services:
  app:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

### Health Checks
```bash
# Monitor endpoints
curl -f http://localhost:8000/health
curl -f http://localhost:3000/_next/health
```

## 🔐 Security

### Backend Security
```python
# Add security headers
from fastapi.middleware.trustedhost import TrustedHostMiddleware

app.add_middleware(
    TrustedHostMiddleware, 
    allowed_hosts=["your-domain.com", "*.your-domain.com"]
)
```

### Environment Security
```bash
# Secure file permissions
chmod 600 .env
chown root:root .env

# Firewall rules
ufw allow 22    # SSH
ufw allow 80    # HTTP
ufw allow 443   # HTTPS
ufw deny 8000   # Block direct backend access
ufw enable
```

### API Rate Limiting
```python
# Add rate limiting
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/api/v1/strategies/generate")
@limiter.limit("5/minute")
async def generate_strategy(request: Request, ...):
    ...
```

## 📈 Scaling

### Horizontal Scaling
```yaml
# docker-compose.scale.yml
version: '3.8'
services:
  backend:
    deploy:
      replicas: 3
      
  frontend:
    deploy:
      replicas: 2
```

### Load Balancing
```nginx
upstream backend {
    server backend1:8000;
    server backend2:8000;
    server backend3:8000;
}

upstream frontend {
    server frontend1:3000;
    server frontend2:3000;
}
```

### Auto-scaling (Kubernetes)
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: backend-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: backend
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

## 💾 Backup Strategy

### Database Backup
```bash
#!/bin/bash
# backup.sh
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
pg_dump $DATABASE_URL > backups/db_$TIMESTAMP.sql
aws s3 cp backups/db_$TIMESTAMP.sql s3://your-backup-bucket/

# Keep only last 7 days
find backups/ -name "db_*.sql" -mtime +7 -delete
```

### Automated Backups
```yaml
# docker-compose.backup.yml
version: '3.8'
services:
  backup:
    image: postgres:13
    environment:
      PGPASSWORD: ${DB_PASSWORD}
    volumes:
      - ./backups:/backups
    command: |
      bash -c "
        while true; do
          pg_dump -h db -U ${DB_USER} ${DB_NAME} > /backups/backup_$$(date +%Y%m%d_%H%M%S).sql
          find /backups -name '*.sql' -mtime +7 -delete
          sleep 86400  # Daily backup
        done
      "
```

## 🚨 Troubleshooting

### Common Issues

**1. Out of Memory**
```bash
# Check memory usage
docker stats
# Increase container memory limits
```

**2. SSL Certificate Issues**
```bash
# Test SSL
curl -I https://your-domain.com
# Renew certificate
sudo certbot renew
```

**3. Database Connection Errors**
```bash
# Check database connectivity
docker exec -it postgres psql -U user -d database
# Restart database
docker-compose restart db
```

**4. High CPU Usage**
```bash
# Check AI model usage
htop
# Scale backend services
docker-compose up --scale backend=3
```

## 📋 Deployment Checklist

### Pre-deployment
- [ ] Environment variables configured
- [ ] Database migrations run
- [ ] SSL certificates obtained
- [ ] DNS records configured
- [ ] Firewall rules set
- [ ] Monitoring setup
- [ ] Backup strategy implemented

### Post-deployment
- [ ] Health checks passing
- [ ] SSL certificate valid
- [ ] WebSocket connections working
- [ ] AI agent responding
- [ ] Performance metrics normal
- [ ] Error monitoring active
- [ ] Backup routine tested

### Maintenance
- [ ] Weekly security updates
- [ ] Monthly backup verification
- [ ] Quarterly performance review
- [ ] Bi-annual disaster recovery test

## 🎯 Platform-Specific Guides

### [Deploy to DigitalOcean App Platform](docs/deploy-digitalocean.md)
### [Deploy to AWS with Terraform](docs/deploy-aws.md)
### [Deploy to Kubernetes](docs/deploy-k8s.md)
### [Deploy to Railway](docs/deploy-railway.md)

## 💰 Cost Optimization

- Use spot instances for non-critical workloads
- Implement intelligent AI model caching
- Set up auto-scaling to handle traffic spikes
- Monitor API usage and optimize calls
- Use CDN for static assets

Your AI Sales & Marketing Assistant is now production-ready! 🚀