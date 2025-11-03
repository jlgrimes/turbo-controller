#!/bin/bash
# Script to kill background joystick_loop.py processes

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "?? Killing joystick_loop.py background processes..."

# Kill joystick_loop.py processes
JOYSTICK_PIDS=$(ps aux | grep "[j]oystick_loop.py" | awk '{print $2}')

if [ -n "$JOYSTICK_PIDS" ]; then
    echo "?? Found joystick_loop.py processes: $JOYSTICK_PIDS"
    for PID in $JOYSTICK_PIDS; do
        echo "   Killing process $PID..."
        kill "$PID" 2>/dev/null
        sleep 1
        # Force kill if still running
        if kill -0 "$PID" 2>/dev/null; then
            echo "   Force killing process $PID..."
            kill -9 "$PID" 2>/dev/null
        fi
    done
    echo "? Joystick loop processes killed"
else
    echo "??  No joystick_loop.py processes found"
fi

echo ""
echo "? Done!"
