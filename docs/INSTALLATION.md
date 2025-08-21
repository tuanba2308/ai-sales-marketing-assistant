# Installation Guide

This guide will help you set up the AI Sales & Marketing Assistant on your local machine or server.

## 🔧 Prerequisites

### Required Software
- **Python 3.8+** - For the backend API
- **Node.js 18+** - For the frontend application  
- **npm** - Node package manager
- **Git** - Version control

### Required API Keys
- **OpenAI API Key** - For GPT-4 strategy generation (required)
- **Anthropic API Key** - For Claude fallback (optional but recommended)

## 🚀 Quick Start (Automated Setup)

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/ai-sales-marketing-assistant.git
   cd ai-sales-marketing-assistant
   ```

2. **Run the setup script**
   ```bash
   chmod +x scripts/setup.sh
   ./scripts/setup.sh
   ```

3. **Add your API keys**
   ```bash
   # Edit the .env file
   nano .env
   
   # Add your OpenAI API key
   OPENAI_API_KEY=sk-your-openai-api-key-here
   ```

4. **Start the development servers**
   ```bash
   ./scripts/dev.sh
   ```

5. **Open your browser**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## 📋 Manual Installation

### Backend Setup

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Setup environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys
   ```

5. **Initialize database**
   ```bash
   python -c "from database.database import init_db; import asyncio; asyncio.run(init_db())"
   ```

6. **Start backend server**
   ```bash
   python main.py
   ```

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start development server**
   ```bash
   npm run dev
   ```

## 🐳 Docker Installation

### Using Docker Compose (Recommended for Production)

1. **Clone repository**
   ```bash
   git clone https://github.com/yourusername/ai-sales-marketing-assistant.git
   cd ai-sales-marketing-assistant
   ```

2. **Setup environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys
   ```

3. **Start with Docker Compose**
   ```bash
   docker-compose up -d
   ```

4. **Access the application**
   - Frontend: http://localhost
   - Backend API: http://localhost/api
   - API Documentation: http://localhost/docs

### Individual Docker Containers

**Backend:**
```bash
cd backend
docker build -t ai-assistant-backend .
docker run -p 8000:8000 --env-file .env ai-assistant-backend
```

**Frontend:**
```bash
cd frontend
docker build -t ai-assistant-frontend .
docker run -p 3000:3000 ai-assistant-frontend
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the root directory:

```bash
# AI API Keys (Required)
OPENAI_API_KEY=sk-your-openai-api-key-here
ANTHROPIC_API_KEY=sk-ant-your-anthropic-api-key-here

# Database
DATABASE_URL=sqlite:///./ai_assistant.db

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=http://localhost:3000

# Frontend URLs
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

### API Key Setup

1. **OpenAI API Key**
   - Go to https://platform.openai.com/api-keys
   - Create a new API key
   - Add to `.env` as `OPENAI_API_KEY=sk-...`

2. **Anthropic API Key** (Optional)
   - Go to https://console.anthropic.com/
   - Create a new API key
   - Add to `.env` as `ANTHROPIC_API_KEY=sk-ant-...`

## 🔍 Verification

### Check Backend Status
```bash
curl http://localhost:8000/health
```

### Check Agent Status
```bash
curl http://localhost:8000/api/v1/agent/status
```

### Test Strategy Generation
```bash
curl -X POST http://localhost:8000/api/v1/strategies/generate \
  -H "Content-Type: application/json" \
  -d '{"description": "AI-powered project management tool for remote teams"}'
```

## 🚨 Troubleshooting

### Common Issues

**1. Python version error**
```bash
# Check Python version
python3 --version
# Should be 3.8 or higher
```

**2. Node.js version error**
```bash
# Check Node.js version
node --version
# Should be 18 or higher
```

**3. API key not working**
- Ensure the key starts with `sk-` for OpenAI
- Check that the key is active and has sufficient credits
- Verify no extra spaces in the `.env` file

**4. Database permission errors**
```bash
# Create data directory with proper permissions
mkdir -p data
chmod 755 data
```

**5. Port already in use**
```bash
# Find process using port 8000
lsof -i :8000
# Kill the process
kill -9 <PID>
```

**6. Frontend build errors**
```bash
# Clear npm cache
npm cache clean --force
# Delete node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Logs and Debugging

**Backend logs:**
```bash
tail -f backend/logs/app.log
```

**Check database:**
```bash
sqlite3 ai_assistant.db ".tables"
```

**Frontend console:**
- Open browser dev tools (F12)
- Check Console tab for errors

## 🎯 Next Steps

After successful installation:

1. Read the [API Documentation](API.md)
2. Check the [User Guide](USER_GUIDE.md)
3. Explore [Agent Configuration](AGENT_CONFIG.md)
4. Set up [Deployment](DEPLOYMENT.md) for production

## 💡 Performance Tips

- Use SSD storage for better database performance
- Allocate at least 2GB RAM for optimal AI model responses
- Enable Redis caching for production deployments
- Use environment-specific `.env` files for different stages

## 🆘 Getting Help

If you encounter issues:

1. Check the [Troubleshooting Guide](TROUBLESHOOTING.md)
2. Search [GitHub Issues](https://github.com/yourusername/ai-sales-marketing-assistant/issues)
3. Create a new issue with detailed error information