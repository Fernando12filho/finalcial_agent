#!/bin/bash

# Financial Agent - Setup Script for macOS
set -e

echo "🚀 Financial Agent Setup"
echo ""

# Check Python version
echo "✓ Checking Python..."
if ! command -v python3 &> /dev/null; then
    echo "✗ Python3 not found. Please install Python 3.9+"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "  Using Python $PYTHON_VERSION"

# Create virtual environment
echo ""
echo "✓ Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate

# Upgrade pip
echo ""
echo "✓ Upgrading pip..."
pip install --quiet --upgrade pip setuptools wheel

# Install requirements
echo ""
echo "✓ Installing dependencies..."
pip install --quiet --only-binary :all: -r requirements.txt
pip install --quiet 'click==8.1.7'

# Initialize database
echo ""
echo "✓ Initializing database..."
python main.py init

# Check Ollama
echo ""
echo "✓ Checking Ollama..."
if command -v ollama &> /dev/null; then
    echo "  ✓ Ollama found"
else
    echo "  ⚠ Ollama not found"
    echo ""
    echo "To enable AI categorization, install Ollama:"
    echo "  1. Download: https://ollama.ai/download"
    echo "  2. Install and run: ollama serve"
    echo "  3. Pull model: ollama pull mistral"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Start Ollama (in a new terminal): ollama serve"
echo "2. Download Mistral: ollama pull mistral"
echo "3. Check status: python main.py check"
echo "4. Add account: python main.py account-add Chase checking"
echo ""
echo "📖 For more help: python main.py --help"
