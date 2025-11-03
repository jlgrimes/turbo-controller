#!/usr/bin/env python3
"""
Web UI Controller for Nintendo Switch
Uses nxbt to create a controller and provides a web interface for on-the-fly button presses.
"""

import nxbt
import time
import threading
import subprocess
import select
import sys
import os
from flask import Flask, render_template_string, jsonify, request
import json
from automations import AutomationRunner, turbo_zl_a_automation, joystick_loop_automation, joystick_up_down_automation

app = Flask(__name__)


def check_root_permissions():
    """Check if running with root permissions (required for nxbt)"""
    if os.geteuid() != 0:
        return False
    return True

# Global controller state
controller_state = {
    'nx': None,
    'controller_index': None,
    'is_connected': False,
    'is_pairing': False,
    'pairing_status': 'not_started',
    'automation_runner': None,
    'auto_pairing_thread': None
}

# HTML template for the web UI
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Switch Controller Web UI</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }
        h1 {
            color: #333;
            margin-bottom: 10px;
            text-align: center;
        }
        .status {
            text-align: center;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 20px;
            font-weight: bold;
        }
        .status.connected {
            background: #d4edda;
            color: #155724;
        }
        .status.pairing {
            background: #fff3cd;
            color: #856404;
        }
        .status.disconnected {
            background: #f8d7da;
            color: #721c24;
        }
        .button-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
            gap: 15px;
            margin-bottom: 30px;
        }
        .button {
            padding: 20px;
            font-size: 18px;
            font-weight: bold;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            transition: all 0.2s;
            color: white;
            text-shadow: 0 1px 2px rgba(0,0,0,0.2);
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        .button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 12px rgba(0,0,0,0.2);
        }
        .button:active {
            transform: translateY(0);
        }
        .button:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        .button-face { background: #4CAF50; }
        .button-shoulder { background: #FF9800; }
        .button-trigger { background: #2196F3; }
        .button-dpad { background: #9C27B0; }
        .button-stick { background: #607D8B; }
        .button-special { background: #F44336; }
        .joystick-section {
            margin-top: 30px;
            padding-top: 30px;
            border-top: 2px solid #eee;
        }
        .joystick-controls {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 20px;
        }
        .joystick-panel {
            background: #f5f5f5;
            padding: 20px;
            border-radius: 10px;
        }
        .joystick-panel h3 {
            margin-bottom: 15px;
            color: #333;
        }
        .joystick-directions {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 10px;
            max-width: 300px;
        }
        .joystick-directions .button {
            padding: 15px;
            font-size: 14px;
        }
        .joystick-directions .button:first-child,
        .joystick-directions .button:last-child {
            grid-column: span 3;
        }
        .automation-section {
            margin-top: 30px;
            padding-top: 30px;
            border-top: 2px solid #eee;
        }
        .automation-item {
            background: #f9f9f9;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 15px;
            display: flex;
            flex-direction: column;
            gap: 10px;
        }
        .automation-item-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .automation-item-controls {
            display: flex;
            align-items: center;
            gap: 10px;
            margin-left: auto;
        }
        .automation-item h3 {
            margin: 0;
            color: #333;
            flex: 1;
        }
        .automation-toggle {
            padding: 10px 20px;
            font-size: 16px;
            font-weight: bold;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.2s;
            min-width: 100px;
        }
        .automation-toggle.start {
            background: #4CAF50;
            color: white;
        }
        .automation-toggle.stop {
            background: #f44336;
            color: white;
        }
        .automation-toggle:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0,0,0,0.2);
        }
        .automation-status {
            padding: 5px 15px;
            border-radius: 15px;
            font-size: 14px;
            font-weight: bold;
            margin-left: 15px;
        }
        .automation-status.running {
            background: #d4edda;
            color: #155724;
        }
        .automation-status.stopped {
            background: #f8d7da;
            color: #721c24;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>?? Switch Controller Web UI</h1>
        <div id="status" class="status disconnected">Disconnected</div>
        
        <div class="automation-section">
            <h2>?? Automations</h2>
            <div class="automation-item">
                <div class="automation-item-header">
                    <h3>Turbo ZL+A</h3>
                    <span id="automation-turbo-status" class="automation-status stopped">Stopped</span>
                    <button id="automation-turbo-btn" class="automation-toggle start" onclick="toggleAutomation('turbo_zl_a')">Start</button>
                </div>
            </div>
            <div class="automation-item">
                <div class="automation-item-header">
                    <h3>Joystick Loop (Left ? Right)</h3>
                    <span id="automation-joystick-status" class="automation-status stopped">Stopped</span>
                    <button id="automation-joystick-btn" class="automation-toggle start" onclick="toggleAutomation('joystick_loop')">Start</button>
                </div>
            </div>
            <div class="automation-item">
                <div class="automation-item-header">
                    <h3>Joystick Up/Down (Up ? Down)</h3>
                    <span id="automation-joystick-updown-status" class="automation-status stopped">Stopped</span>
                    <button id="automation-joystick-updown-btn" class="automation-toggle start" onclick="toggleAutomation('joystick_up_down')">Start</button>
                </div>
            </div>
        </div>
        
        <div class="button-grid">
            <button class="button button-face" onclick="pressButton('A')">A</button>
            <button class="button button-face" onclick="pressButton('B')">B</button>
            <button class="button button-face" onclick="pressButton('X')">X</button>
            <button class="button button-face" onclick="pressButton('Y')">Y</button>
            
            <button class="button button-shoulder" onclick="pressButton('L')">L</button>
            <button class="button button-shoulder" onclick="pressButton('R')">R</button>
            <button class="button button-trigger" onclick="pressButton('ZL')">ZL</button>
            <button class="button button-trigger" onclick="pressButton('ZR')">ZR</button>
            
            <button class="button button-dpad" onclick="pressButton('DPAD_UP')">?</button>
            <button class="button button-dpad" onclick="pressButton('DPAD_DOWN')">?</button>
            <button class="button button-dpad" onclick="pressButton('DPAD_LEFT')">?</button>
            <button class="button button-dpad" onclick="pressButton('DPAD_RIGHT')">?</button>
            
            <button class="button button-special" onclick="pressButton('PLUS')">+</button>
            <button class="button button-special" onclick="pressButton('MINUS')">-</button>
            <button class="button button-special" onclick="pressButton('HOME')">HOME</button>
            <button class="button button-special" onclick="pressButton('CAPTURE')">CAPTURE</button>
        </div>
        
        <div class="joystick-section">
            <h2>Joystick Controls</h2>
            <div class="joystick-controls">
                <div class="joystick-panel">
                    <h3>Left Stick</h3>
                    <div class="joystick-directions">
                        <button class="button button-stick" onclick="pressStick('LEFT_STICK', 0, -100)">?</button>
                        <button class="button button-stick" onclick="pressStick('LEFT_STICK', -100, 0)">?</button>
                        <button class="button button-stick" onclick="pressStick('LEFT_STICK', 0, 0)">Center</button>
                        <button class="button button-stick" onclick="pressStick('LEFT_STICK', 100, 0)">?</button>
                        <button class="button button-stick" onclick="pressStick('LEFT_STICK', 0, 100)">?</button>
                        <button class="button button-stick" onclick="pressStick('LEFT_STICK', 100, 100)">?</button>
                        <button class="button button-stick" onclick="pressStick('LEFT_STICK', -100, 100)">?</button>
                        <button class="button button-stick" onclick="pressStick('LEFT_STICK', -100, -100)">?</button>
                        <button class="button button-stick" onclick="pressStick('LEFT_STICK', 100, -100)">?</button>
                    </div>
                </div>
                <div class="joystick-panel">
                    <h3>Right Stick</h3>
                    <div class="joystick-directions">
                        <button class="button button-stick" onclick="pressStick('RIGHT_STICK', 0, -100)">?</button>
                        <button class="button button-stick" onclick="pressStick('RIGHT_STICK', -100, 0)">?</button>
                        <button class="button button-stick" onclick="pressStick('RIGHT_STICK', 0, 0)">Center</button>
                        <button class="button button-stick" onclick="pressStick('RIGHT_STICK', 100, 0)">?</button>
                        <button class="button button-stick" onclick="pressStick('RIGHT_STICK', 0, 100)">?</button>
                        <button class="button button-stick" onclick="pressStick('RIGHT_STICK', 100, 100)">?</button>
                        <button class="button button-stick" onclick="pressStick('RIGHT_STICK', -100, 100)">?</button>
                        <button class="button button-stick" onclick="pressStick('RIGHT_STICK', -100, -100)">?</button>
                        <button class="button button-stick" onclick="pressStick('RIGHT_STICK', 100, -100)">?</button>
                    </div>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        let connected = false;
        
        function updateStatus(status, text) {
            const statusEl = document.getElementById('status');
            statusEl.className = 'status ' + status;
            statusEl.textContent = text;
            connected = status === 'connected';
            
            // Enable/disable buttons
            document.querySelectorAll('.button').forEach(btn => {
                btn.disabled = !connected;
            });
        }
        
        function pressButton(button) {
            if (!connected) {
                alert('Controller not connected!');
                return;
            }
            
            fetch('/api/press_button', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({button: button})
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    alert('Error: ' + data.error);
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('Failed to press button');
            });
        }
        
        function pressStick(stick, x, y) {
            if (!connected) {
                alert('Controller not connected!');
                return;
            }
            
            fetch('/api/press_stick', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({stick: stick, x: x, y: y})
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    alert('Error: ' + data.error);
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('Failed to move stick');
            });
        }
        
        // Poll status
        function checkStatus() {
            fetch('/api/status')
                .then(response => response.json())
                .then(data => {
                    if (data.error) {
                        updateStatus('disconnected', '? ' + data.error);
                    } else if (data.connected) {
                        updateStatus('connected', '? Connected');
                    } else if (data.pairing) {
                        updateStatus('pairing', '?? Pairing...');
                    } else {
                        updateStatus('disconnected', '? Disconnected');
                    }
                })
                .catch(error => console.error('Status check error:', error));
        }
        
        // Check status every second
        setInterval(checkStatus, 1000);
        checkStatus();
        
        // Automation controls
        function toggleAutomation(name) {
            if (!connected) {
                alert('Controller not connected!');
                return;
            }
            
            // Map automation names to HTML element IDs
            const idMap = {
                'turbo_zl_a': 'turbo',
                'joystick_loop': 'joystick',
                'joystick_up_down': 'joystick-updown'
            };
            const idSuffix = idMap[name] || name;
            
            const btn = document.getElementById('automation-' + idSuffix + '-btn');
            const status = document.getElementById('automation-' + idSuffix + '-status');
            
            if (!btn || !status) {
                alert('Could not find automation controls!');
                return;
            }
            
            const isRunning = btn.textContent === 'Stop';
            
            fetch('/api/toggle_automation', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({automation: name, action: isRunning ? 'stop' : 'start'})
            })
            .then(response => {
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                return response.json();
            })
            .then(data => {
                if (data.error) {
                    console.error('Automation error:', data.error);
                    alert('Error: ' + data.error);
                } else {
                    console.log('Automation toggled:', name, 'running:', data.running);
                    updateAutomationUI(name, data.running);
                }
            })
            .catch(error => {
                console.error('Error toggling automation:', error);
                alert('Failed to toggle automation: ' + error.message);
            });
        }
        
        function updateAutomationUI(name, running) {
            // Map automation names to HTML element IDs
            const idMap = {
                'turbo_zl_a': 'turbo',
                'joystick_loop': 'joystick',
                'joystick_up_down': 'joystick-updown'
            };
            const idSuffix = idMap[name] || name;
            const btn = document.getElementById('automation-' + idSuffix + '-btn');
            const status = document.getElementById('automation-' + idSuffix + '-status');
            
            if (running) {
                btn.textContent = 'Stop';
                btn.className = 'automation-toggle stop';
                status.textContent = 'Running';
                status.className = 'automation-status running';
            } else {
                btn.textContent = 'Start';
                btn.className = 'automation-toggle start';
                status.textContent = 'Stopped';
                status.className = 'automation-status stopped';
            }
        }
        
        // Check automation status
        function checkAutomations() {
            fetch('/api/automation_status')
                .then(response => response.json())
                .then(data => {
                    updateAutomationUI('turbo_zl_a', data.turbo_zl_a || false);
                    updateAutomationUI('joystick_loop', data.joystick_loop || false);
                    updateAutomationUI('joystick_up_down', data.joystick_up_down || false);
                })
                .catch(error => console.error('Automation status check error:', error));
        }
        
        // Check automation status every second
        setInterval(checkAutomations, 1000);
        checkAutomations();
    </script>
</body>
</html>
"""


def setup_auto_pairing():
    """Set up automatic pairing acceptance using bluetoothctl"""
    try:
        print("[Auto-Pairing] Setting up automatic pairing acceptance...")
        
        # Configure bluetoothctl to automatically accept pairings
        # Use NoInputNoOutput agent which auto-accepts
        subprocess.run(
            ['sudo', 'bluetoothctl', 'agent', 'NoInputNoOutput'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=5
        )
        
        subprocess.run(
            ['sudo', 'bluetoothctl', 'default-agent'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=5
        )
        
        print("[Auto-Pairing] Automatic pairing enabled (will auto-accept pairing requests)")
        return True
    except subprocess.TimeoutExpired:
        print("[Auto-Pairing] Warning: Timeout setting up auto-pairing")
        return False
    except Exception as e:
        print(f"[Auto-Pairing] Warning: Could not set up auto-pairing: {e}")
        print("[Auto-Pairing] You may need to manually accept pairing in bluetoothctl")
        return False


def monitor_pairing_requests():
    """Monitor bluetoothctl for pairing requests and auto-accept them"""
    try:
        # Start bluetoothctl and monitor for pairing prompts
        process = subprocess.Popen(
            ['sudo', 'bluetoothctl'],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1
        )
        
        # Send initial commands
        process.stdin.write("agent NoInputNoOutput\n")
        process.stdin.write("default-agent\n")
        process.stdin.flush()
        
        print("[Auto-Pairing] Monitoring for pairing requests...")
        
        # Monitor output for pairing requests
        while controller_state['is_pairing']:
            if process.poll() is not None:
                break
            
            # Try to read any output (non-blocking)
            try:
                # Use select for non-blocking read (Linux only)
                if select.select([process.stdout], [], [], 0.5)[0]:
                    line = process.stdout.readline()
                    if line:
                        line_lower = line.lower()
                        # Look for pairing request patterns
                        if 'pair' in line_lower or 'request' in line_lower:
                            print(f"[Auto-Pairing] Detected pairing request: {line.strip()}")
                            # Auto-accept by sending 'yes' if prompted
                            if 'yes/no' in line_lower or 'accept' in line_lower:
                                process.stdin.write("yes\n")
                                process.stdin.flush()
                                print("[Auto-Pairing] Automatically accepted pairing request")
            except (OSError, ValueError):
                # select doesn't work on all systems, just continue
                time.sleep(0.5)
                continue
        
        process.terminate()
        try:
            process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            process.kill()
    except Exception as e:
        print(f"[Auto-Pairing] Error in monitoring thread: {e}")


def init_controller():
    """Initialize the controller in a background thread"""
    print("??  WARNING: nxbt will temporarily modify your Bluetooth configuration.")
    print("   Your Bluetooth mouse, keyboard, and other devices may disconnect.")
    print("   They should reconnect automatically after the script exits.\n")
    
    # Check for root permissions
    if not check_root_permissions():
        error_msg = (
            "? ERROR: Root permissions required!\n"
            "\n"
            "nxbt needs root permissions to modify Bluetooth systemd configuration.\n"
            "Please run this script with sudo:\n"
            "\n"
            "    sudo ./web_controller.sh\n"
            "\n"
            "Or:\n"
            "\n"
            "    sudo python web_controller.py\n"
        )
        print(error_msg)
        controller_state['pairing_status'] = 'permission_error'
        return
    
    # Set up automatic pairing acceptance
    setup_auto_pairing()
    
    # Start background thread to monitor and auto-accept pairing requests
    pairing_thread = threading.Thread(target=monitor_pairing_requests, daemon=True)
    pairing_thread.start()
    controller_state['auto_pairing_thread'] = pairing_thread
    
    try:
        controller_state['nx'] = nxbt.Nxbt()
        controller_state['is_pairing'] = True
        controller_state['pairing_status'] = 'creating'
    except PermissionError as e:
        error_msg = (
            "? PERMISSION ERROR: Could not initialize nxbt\n"
            f"   Error: {e}\n"
            "\n"
            "nxbt requires root permissions to write to systemd configuration.\n"
            "Please run this script with sudo:\n"
            "\n"
            "    sudo ./web_controller.sh\n"
        )
        print(error_msg)
        controller_state['pairing_status'] = 'permission_error'
        return
    except Exception as e:
        error_msg = (
            f"? ERROR: Failed to initialize nxbt: {e}\n"
            "Please check your Bluetooth adapter and try again.\n"
        )
        print(error_msg)
        controller_state['pairing_status'] = 'error'
        return
    
    print("Creating Nintendo Switch controller...")
    controller_state['controller_index'] = controller_state['nx'].create_controller(nxbt.PRO_CONTROLLER)
    print(f"Controller created at index {controller_state['controller_index']}")
    
    controller_state['pairing_status'] = 'waiting'
    print("\n" + "="*60)
    print("PAIRING INSTRUCTIONS:")
    print("="*60)
    print("1. On your Switch/Switch 2, go to:")
    print("   System Settings ? Controllers and Sensors ? Change Grip/Order")
    print("2. Press L+R on any connected controller to enter pairing mode")
    print("3. The Switch should detect 'Pro Controller'")
    print("4. Pairing will be automatically accepted!")
    print("="*60)
    port = int(os.environ.get('PORT', 5000))
    print("\nWaiting for Switch to pair...")
    print(f"(Open the web UI at http://localhost:{port})")
    print("(Pairing requests will be automatically accepted)")
    
    try:
        controller_state['nx'].wait_for_connection(controller_state['controller_index'])
        controller_state['is_connected'] = True
        controller_state['is_pairing'] = False
        controller_state['pairing_status'] = 'connected'
        
        # Initialize automation runner
        controller_state['automation_runner'] = AutomationRunner(
            controller_state['nx'],
            controller_state['controller_index']
        )
        
        print("? Controller connected successfully!")
    except Exception as e:
        print(f"? Pairing error: {e}")
        controller_state['is_pairing'] = False
        controller_state['pairing_status'] = 'error'


@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route('/api/status')
def status():
    status_info = {
        'connected': controller_state['is_connected'],
        'pairing': controller_state['is_pairing'],
        'status': controller_state['pairing_status']
    }
    
    # Add error message if permission error
    if controller_state['pairing_status'] == 'permission_error':
        status_info['error'] = 'Root permissions required. Run with sudo.'
    
    return jsonify(status_info)


@app.route('/api/press_button', methods=['POST'])
def press_button():
    if not controller_state['is_connected']:
        return jsonify({'error': 'Controller not connected'}), 400
    
    data = request.json
    button_name = data.get('button')
    
    # Map button names to nxbt constants
    button_map = {
        'A': nxbt.Buttons.A,
        'B': nxbt.Buttons.B,
        'X': nxbt.Buttons.X,
        'Y': nxbt.Buttons.Y,
        'L': nxbt.Buttons.L,
        'R': nxbt.Buttons.R,
        'ZL': nxbt.Buttons.ZL,
        'ZR': nxbt.Buttons.ZR,
        'PLUS': nxbt.Buttons.PLUS,
        'MINUS': nxbt.Buttons.MINUS,
        'HOME': nxbt.Buttons.HOME,
        'CAPTURE': nxbt.Buttons.CAPTURE,
        'DPAD_UP': nxbt.Buttons.DPAD_UP,
        'DPAD_DOWN': nxbt.Buttons.DPAD_DOWN,
        'DPAD_LEFT': nxbt.Buttons.DPAD_LEFT,
        'DPAD_RIGHT': nxbt.Buttons.DPAD_RIGHT,
    }
    
    if button_name not in button_map:
        return jsonify({'error': f'Unknown button: {button_name}'}), 400
    
    try:
        controller_state['nx'].press_buttons(
            controller_state['controller_index'],
            [button_map[button_name]],
            down=0.1,
            up=0.1
        )
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/press_stick', methods=['POST'])
def press_stick():
    if not controller_state['is_connected']:
        return jsonify({'error': 'Controller not connected'}), 400
    
    data = request.json
    stick_name = data.get('stick')
    x = int(data.get('x', 0))
    y = int(data.get('y', 0))
    
    stick_map = {
        'LEFT_STICK': nxbt.Sticks.LEFT_STICK,
        'RIGHT_STICK': nxbt.Sticks.RIGHT_STICK,
    }
    
    if stick_name not in stick_map:
        return jsonify({'error': f'Unknown stick: {stick_name}'}), 400
    
    try:
        controller_state['nx'].tilt_stick(
            controller_state['controller_index'],
            stick_map[stick_name],
            x=x,
            y=y,
            tilted=0.2,
            released=0.1
        )
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/toggle_automation', methods=['POST'])
def toggle_automation():
    try:
        if not controller_state['is_connected']:
            print(f"[toggle_automation] Controller not connected")
            return jsonify({'error': 'Controller not connected'}), 400
        
        if controller_state['automation_runner'] is None:
            print(f"[toggle_automation] Automation runner not initialized")
            return jsonify({'error': 'Automation runner not initialized'}), 500
        
        data = request.json
        if not data:
            print(f"[toggle_automation] No JSON data received")
            return jsonify({'error': 'No data received'}), 400
            
        automation_name = data.get('automation')
        action = data.get('action')  # 'start' or 'stop'
        
        print(f"[toggle_automation] Request: automation={automation_name}, action={action}")
        
        automation_map = {
            'turbo_zl_a': ('turbo_zl_a', turbo_zl_a_automation),
            'joystick_loop': ('joystick_loop', joystick_loop_automation),
            'joystick_up_down': ('joystick_up_down', joystick_up_down_automation),
        }
        
        if automation_name not in automation_map:
            print(f"[toggle_automation] Unknown automation: {automation_name}")
            return jsonify({'error': f'Unknown automation: {automation_name}'}), 400
        
        runner = controller_state['automation_runner']
        name, func = automation_map[automation_name]
        
        if action == 'start':
            print(f"[toggle_automation] Starting automation: {name}")
            success = runner.start_automation(name, func)
            if success:
                print(f"[toggle_automation] Automation {name} started successfully")
                return jsonify({'success': True, 'running': True})
            else:
                print(f"[toggle_automation] Automation {name} already running")
                return jsonify({'error': 'Automation already running'}), 400
        elif action == 'stop':
            print(f"[toggle_automation] Stopping automation: {name}")
            success = runner.stop_automation(name)
            if success:
                print(f"[toggle_automation] Automation {name} stopped successfully")
                return jsonify({'success': True, 'running': False})
            else:
                print(f"[toggle_automation] Automation {name} not running")
                return jsonify({'error': 'Automation not running'}), 400
        else:
            print(f"[toggle_automation] Invalid action: {action}")
            return jsonify({'error': 'Invalid action'}), 400
    except Exception as e:
        print(f"[toggle_automation] Exception: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@app.route('/api/automation_status')
def automation_status():
    if controller_state['automation_runner'] is None:
        return jsonify({
            'turbo_zl_a': False,
            'joystick_loop': False,
            'joystick_up_down': False
        })
    
    runner = controller_state['automation_runner']
    return jsonify({
        'turbo_zl_a': runner.is_running('turbo_zl_a'),
        'joystick_loop': runner.is_running('joystick_loop'),
        'joystick_up_down': runner.is_running('joystick_up_down')
    })


def main():
    print("Starting Switch Controller Web UI...")
    print("="*60)
    
    # Check permissions upfront
    if not check_root_permissions():
        print("\n??  WARNING: Not running as root!")
        print("   nxbt requires root permissions to modify Bluetooth configuration.")
        print("   The controller initialization may fail.")
        print("   Consider running with: sudo ./web_controller.sh\n")
    
    # Initialize controller in background thread
    controller_thread = threading.Thread(target=init_controller, daemon=True)
    controller_thread.start()
    
    port = int(os.environ.get('PORT', 5000))
    print(f"\n?? Web UI starting at http://localhost:{port}")
    print("   Open this URL in your browser to control the controller")
    print("\nPress Ctrl+C to stop the server and disconnect the controller.\n")
    
    try:
        app.run(host='0.0.0.0', port=port, debug=False)
    except KeyboardInterrupt:
        print("\n\nStopping web server...")
        if controller_state['controller_index'] is not None:
            print("Removing controller...")
            controller_state['nx'].remove_controller(controller_state['controller_index'])
        print("Controller removed.")
        print("\nBluetooth configuration should be restored.")
        print("If your mouse/keyboard don't reconnect automatically, try:")
        print("  - Turning Bluetooth off and on again")
        print("  - Restarting the Bluetooth service: sudo systemctl restart bluetooth")
        print("Goodbye!")


if __name__ == "__main__":
    main()
