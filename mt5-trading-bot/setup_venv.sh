#!/bin/bash
# Virtual Environment Setup Script
# This avoids all permission issues

echo "============================================================"
echo "Setting up Virtual Environment for MT5 Trading Bot"
echo "============================================================"
echo ""

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if venv already exists
if [ -d "venv" ]; then
    echo "⚠ Virtual environment already exists."
    read -p "Do you want to recreate it? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Removing existing virtual environment..."
        rm -rf venv
    else
        echo "Using existing virtual environment."
        echo ""
        echo "To activate it, run:"
        echo "  source venv/bin/activate"
        exit 0
    fi
fi

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

if [ $? -ne 0 ]; then
    echo "❌ Failed to create virtual environment"
    echo "Make sure python3 is installed: python3 --version"
    exit 1
fi

echo "✓ Virtual environment created"
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing dependencies from requirements.txt..."
echo "This may take a few minutes..."
echo ""

pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo ""
    echo "============================================================"
    echo "✓ Setup Complete!"
    echo "============================================================"
    echo ""
    echo "Virtual environment is ready!"
    echo ""
    echo "To use it in the future:"
    echo "  1. cd $(pwd)"
    echo "  2. source venv/bin/activate"
    echo "  3. python main.py  (or python run_dashboard.py)"
    echo ""
    echo "To deactivate when done:"
    echo "  deactivate"
    echo ""
else
    echo ""
    echo "============================================================"
    echo "⚠ Some packages may have failed to install"
    echo "============================================================"
    echo ""
    echo "Try installing manually:"
    echo "  source venv/bin/activate"
    echo "  pip install <package-name>"
fi
