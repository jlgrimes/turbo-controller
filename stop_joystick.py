#!/usr/bin/env python3
"""
Script to stop joystick automation
Can stop automation via web API or by killing processes
"""

import os
import sys
import signal
import subprocess
import time

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

PORT = int(os.environ.get('PORT', 5000))


def stop_via_api():
    """Try to stop automation via web API"""
    if not HAS_REQUESTS:
        return False
    
    try:
        url = f"http://localhost:{PORT}/api/toggle_automation"
        response = requests.post(
            url,
            json={"automation": "joystick_loop", "action": "stop"},
            timeout=2
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print("? Automation stopped via web API")
                return True
    except Exception:
        pass  # Web controller not running or not accessible
    
    return False


def kill_processes_by_name(name):
    """Kill processes by name"""
    try:
        # Use pgrep to find processes
        result = subprocess.run(
            ['pgrep', '-f', name],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            pids = result.stdout.strip().split('\n')
            pids = [pid for pid in pids if pid]
            
            for pid in pids:
                try:
                    pid_int = int(pid)
                    print(f"   Killing process {pid_int} ({name})...")
                    os.kill(pid_int, signal.SIGTERM)
                    time.sleep(1)
                    
                    # Force kill if still alive
                    try:
                        os.kill(pid_int, 0)  # Check if still exists
                        print(f"   Force killing process {pid_int}...")
                        os.kill(pid_int, signal.SIGKILL)
                    except ProcessLookupError:
                        pass  # Already dead
                except (ValueError, ProcessLookupError, PermissionError) as e:
                    print(f"   Could not kill {pid}: {e}")
            
            return len(pids) > 0
    except FileNotFoundError:
        # pgrep not available, try ps
        try:
            result = subprocess.run(
                ['ps', 'aux'],
                capture_output=True,
                text=True
            )
            pids = []
            for line in result.stdout.split('\n'):
                if name in line and 'grep' not in line:
                    parts = line.split()
                    if len(parts) > 1:
                        try:
                            pids.append(int(parts[1]))
                        except ValueError:
                            pass
            
            for pid in pids:
                try:
                    print(f"   Killing process {pid} ({name})...")
                    os.kill(pid, signal.SIGTERM)
                    time.sleep(1)
                    try:
                        os.kill(pid, 0)
                        os.kill(pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                except (ProcessLookupError, PermissionError):
                    pass
            
            return len(pids) > 0
        except Exception:
            pass
    
    return False


def main():
    print("?? Stopping joystick automation...")
    print()
    
    # Try API first
    if stop_via_api():
        return
    
    # Try to kill joystick_loop.py processes
    print("?? Looking for joystick_loop.py processes...")
    if kill_processes_by_name("joystick_loop.py"):
        print("? Joystick loop processes stopped")
    else:
        print("??  No joystick_loop.py processes found")
    
    # Check for web controller
    print()
    print("??  Note: If you want to stop web_controller.py as well, run:")
    print("   pkill -f web_controller.py")
    
    print()
    print("? Done!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n??  Cancelled")
        sys.exit(1)
