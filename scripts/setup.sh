#!/bin/bash

# AI Sales & Marketing Assistant - Setup Script
# This script sets up the development environment

set -e

echo "🚀 Setting up AI Sales & Marketing Assistant..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if required tools are installed
check_requirements() {
    print_status "Checking requirements..."
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3.8+ is required but not installed"
        exit 1
    fi
    
    python_version=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
    if [ "$(printf '%s\n' "3.8" "$python_version" | sort -V | head -n1)" != "3.8" ]; then
        print_error "Python 3.8+ is required. Found: $python_version"
        exit 1
    fi
    
    # Check Node.js
    if ! command -v node &> /dev/null; then
        print_error "Node.js 18+ is required but not installed"
        exit 1
    fi
    
    node_version=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
    if [ "$node_version" -lt 18 ]; then
        print_error "Node.js 18+ is required. Found: v$node_version"
        exit 1
    fi
    
    # Check pip
    if ! command -v pip3 &> /dev/null; then
        print_error "pip3 is required but not installed"
        exit 1
    fi
    
    # Check npm
    if ! command -v npm &> /dev/null; then
        print_error "npm is required but not installed"
        exit 1
    fi
    
    print_success "All requirements satisfied"
}

# Setup environment file
setup_env() {
    print_status "Setting up environment variables..."
    
    if [ ! -f .env ]; then
        cp .env.example .env
        print_warning "Created .env file from template"
        print_warning "Please edit .env and add your API keys before running the application"
    else
        print_success "Environment file already exists"
    fi
    
    # Copy backend env
    if [ ! -f backend/.env ]; then
        cp backend/.env.example backend/.env
        print_success "Created backend/.env from template"
    fi
}

# Setup backend
setup_backend() {
    print_status "Setting up backend..."
    
    cd backend
    
    # Create virtual environment
    if [ ! -d "venv" ]; then
        print_status "Creating Python virtual environment..."
        python3 -m venv venv
        print_success "Virtual environment created"
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Install dependencies
    print_status "Installing Python dependencies..."
    pip install --upgrade pip
    pip install -r requirements.txt
    
    print_success "Backend dependencies installed"
    
    # Initialize database
    print_status "Initializing database..."
    python -c "from database.database import init_db; import asyncio; asyncio.run(init_db())"
    print_success "Database initialized"
    
    cd ..
}

# Setup frontend
setup_frontend() {
    print_status "Setting up frontend..."
    
    cd frontend
    
    # Install dependencies
    print_status "Installing Node.js dependencies..."
    npm install
    
    print_success "Frontend dependencies installed"
    
    cd ..
}

# Create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    
    mkdir -p data
    mkdir -p logs
    mkdir -p nginx/ssl
    
    print_success "Directories created"
}

# Setup development scripts
setup_scripts() {
    print_status "Setting up development scripts..."
    
    # Make scripts executable
    chmod +x scripts/*.sh
    
    print_success "Scripts configured"
}

# Main setup function
main() {
    echo "=============================================="
    echo "🤖 AI Sales & Marketing Assistant Setup"
    echo "=============================================="
    echo ""
    
    check_requirements
    setup_env
    create_directories
    setup_backend
    setup_frontend
    setup_scripts
    
    echo ""
    echo "=============================================="
    print_success "Setup completed successfully! 🎉"
    echo "=============================================="
    echo ""
    echo "Next steps:"
    echo "1. Edit .env file and add your API keys"
    echo "2. Run the development servers:"
    echo "   - Backend: ./scripts/dev-backend.sh"
    echo "   - Frontend: ./scripts/dev-frontend.sh"
    echo "   - Or both: ./scripts/dev.sh"
    echo ""
    echo "3. Open http://localhost:3000 in your browser"
    echo ""
    echo "For production deployment:"
    echo "   docker-compose up -d"
    echo ""
    print_warning "Remember to add your OpenAI API key to the .env file!"
}

# Run main function
main "$@"