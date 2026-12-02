#!/bin/bash

# Architecture Document Reviewer - Quickstart Script
# This script helps you get started quickly with the application

set -e

echo "🏗️  Architecture Document Reviewer - Quickstart"
echo "================================================"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    echo "Please install Python 3.10 or higher and try again."
    exit 1
fi

# Check Python version
python_version=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
required_version="3.10"

if python3 -c "import sys; exit(0 if sys.version_info >= (3, 10) else 1)"; then
    echo "✓ Python found: $(python3 --version)"
else
    echo "❌ Python 3.10 or higher is required for CrewAI."
    echo "Current version: Python $python_version"
    echo "Please upgrade Python and try again."
    exit 1
fi

# Check if pip is available
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is required but not installed."
    exit 1
fi

echo "✓ pip3 found"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo ""
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
fi

# Activate virtual environment
echo ""
echo "🔄 Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"

# Upgrade pip
echo ""
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo ""
echo "📥 Installing requirements..."
pip install -r requirements.txt

# Run setup
echo ""
echo "🔧 Running setup..."
python setup.py

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Setup completed successfully!"
    echo ""
    echo "🚀 Quick Start Options:"
    echo ""
    echo "First, always activate the virtual environment:"
    echo "   source venv/bin/activate"
    echo ""
    echo "Then you can:"
    echo "1. Test the configuration:"
    echo "   python src/main.py test"
    echo ""
    echo "2. Run example usage:"
    echo "   python examples/example_usage.py"
    echo ""
    echo "3. Review a document (CLI):"
    echo "   python src/main.py review your-document.pdf"
    echo ""
    echo "📝 Don't forget to:"
    echo "   - Edit .env file with your API keys"
    echo "   - Add your guidelines to data/guidelines/"
    echo "   - Add Gartner references to data/gartner_reference/"
    echo ""
    echo "📖 For more information, see README.md"
else
    echo "❌ Setup failed. Please check the error messages above."
    exit 1
fi