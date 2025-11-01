#!/bin/bash
# Launcher script for turbo_controller.py
# Activates the virtual environment and runs the script

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

source venv/bin/activate
python turbo_controller.py
