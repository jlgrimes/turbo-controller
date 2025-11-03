#!/bin/bash
# Launcher script for web_controller.py
# Activates the virtual environment and runs the web UI
# NOTE: This script requires root permissions (sudo) for nxbt to work

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "??  This script requires root permissions (sudo) to run nxbt."
    echo "   Please run with: sudo ./web_controller.sh"
    echo ""
    echo "   Or if you prefer to run without sudo (may fail at initialization):"
    echo "   ./web_controller.sh"
    echo ""
    read -p "Continue anyway? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

source venv/bin/activate
python web_controller.py
