# 🤖 AI Sales & Marketing Assistant

Transform simple product descriptions into complete marketing strategies and execution plans with AI-powered automation.

## 🎯 Overview

**Input**: "Accounting software for small businesses"  
**Output**: Complete marketing strategy, execution plan, and performance tracking  
**Goal**: Generate actual sales revenue through AI-driven marketing automation

## ✨ Features

- **Simple Input**: Just describe your product in a few words
- **AI-Powered Strategy**: Complete marketing analysis and planning
- **Real-time Dashboard**: Monitor AI agent status, memory, and performance
- **Learning System**: Improves strategies based on past performance
- **Multi-Product Support**: Track and compare multiple products
- **Zero Setup**: Uses existing OpenAI/Claude APIs

## 🏗️ Architecture

```
├── backend/          # FastAPI Python backend
├── frontend/         # Next.js React frontend (v0.app generated)
├── database/         # SQLite database files
└── docs/            # Documentation
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 18+
- OpenAI API key

### Backend Setup
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# Add your OpenAI API key to .env
python main.py
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Access
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 📊 Dashboard Features

### User Interface
- **Product Input Form**: Simple form to describe your product
- **Strategy Display**: AI-generated marketing strategy with formatting
- **Performance Metrics**: Track success across products

### Admin Dashboard
- **Agent Status Monitor**: Real-time agent status (Active/Idle/Processing/Error)
- **Agent Memory Viewer**: See what the AI has learned and remembers
- **Activity Timeline**: Complete log of agent actions and decisions
- **Performance Analytics**: Charts showing strategy effectiveness over time
- **Control Panel**: Reset agent, clear memory, emergency controls

## 🤖 AI Agent Capabilities

### Current Agent: Sales & Marketing Strategist
- Market analysis and competitor research
- Target audience identification
- Multi-channel marketing plans (Facebook, Google, SEO, content marketing)
- Ad creative and content suggestions
- Step-by-step execution instructions
- Success metrics and KPI definitions
- Performance tracking and optimization

### Future Agents (Roadmap)
- **Content Creation Agent**: Automated content generation
- **Campaign Execution Agent**: Direct integration with ad platforms
- **Customer Journey Agent**: Lead nurturing and conversion optimization
- **Analytics Agent**: Advanced performance analysis and recommendations

## 🛠️ Technical Stack

- **Frontend**: Next.js, React, TypeScript, Tailwind CSS, shadcn/ui
- **Backend**: FastAPI, Python, SQLite, WebSockets
- **AI**: OpenAI GPT-4, Claude (Anthropic)
- **Deployment**: Vercel (frontend), any Python hosting (backend)

## 📈 Example Workflow

1. **Input**: "SaaS project management tool for remote teams"
2. **AI Analysis**: Market research, competitor analysis, target audience
3. **Strategy Generation**: Complete marketing plan with specific tactics
4. **Execution Guide**: Step-by-step instructions for implementation
5. **Performance Tracking**: Monitor results and improve future strategies

## 🔧 Configuration

### Environment Variables (.env)
```
OPENAI_API_KEY=your_openai_api_key
ANTHROPIC_API_KEY=your_claude_api_key
DATABASE_URL=sqlite:///./ai_assistant.db
CORS_ORIGINS=http://localhost:3000
```

## 📚 Documentation

- [Installation Guide](docs/installation.md)
- [API Reference](docs/api.md)
- [Agent Configuration](docs/agent-config.md)
- [Deployment Guide](docs/deployment.md)
- [Troubleshooting](docs/troubleshooting.md)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details

## 🆘 Support

- [GitHub Issues](https://github.com/yourusername/ai-sales-marketing-assistant/issues)
- [Documentation](docs/)
- [API Reference](http://localhost:8000/docs)

---

**Made with ❤️ for entrepreneurs and marketers who want AI to do the heavy lifting**