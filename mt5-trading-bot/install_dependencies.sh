#!/bin/bash
# Dependency Installation Script
# Installs all required packages using --user flag to avoid permission issues

echo "============================================================"
echo "MT5 Trading Bot - Dependency Installation"
echo "============================================================"
echo ""

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: python3 not found. Please install Python 3 first."
    exit 1
fi

echo "Python version:"
python3 --version
echo ""

# Check if pip is available
if ! python3 -m pip --version &> /dev/null; then
    echo "❌ Error: pip not found. Please install pip first."
    exit 1
fi

echo "Pip version:"
python3 -m pip --version
echo ""

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "Installing packages from requirements.txt..."
echo "Using --user flag to install to user directory (no admin rights needed)"
echo ""

# Install packages one by one with --user flag
python3 -m pip install --user -r requirements.txt

if [ $? -eq 0 ]; then
    echo ""
    echo "============================================================"
    echo "✓ Installation completed successfully!"
    echo "============================================================"
    echo ""
    echo "Note: Packages are installed to your user directory."
    echo "If you encounter import errors, make sure your Python path includes:"
    echo "  ~/Library/Python/3.9/lib/python/site-packages"
    echo ""
    echo "You can verify installation by running:"
    echo "  python3 check_and_install_dependencies.py"
else
    echo ""
    echo "============================================================"
    echo "⚠ Some packages may have failed to install"
    echo "============================================================"
    echo ""
    echo "Try installing manually:"
    echo "  python3 -m pip install --user <package-name>"
    echo ""
    echo "Or use a virtual environment:"
    echo "  python3 -m venv venv"
    echo "  source venv/bin/activate"
    echo "  pip install -r requirements.txt"
fi
