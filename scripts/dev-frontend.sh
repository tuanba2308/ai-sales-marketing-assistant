#!/bin/bash

# Development script for frontend only

set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

print_status() {
    echo -e "${BLUE}[FRONTEND]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_status "Starting frontend development server..."

cd frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "Node modules not found. Please run ./scripts/setup.sh first"
    exit 1
fi

# Start the development server
print_status "Frontend server starting on http://localhost:3000"

npm run dev