"""
Automation functions for Switch controller
These can be run as background tasks and controlled via the web UI
"""

import nxbt
import time
import threading

class AutomationRunner:
    """Manages running automations in background threads"""
    
    def __init__(self, nx, controller_index):
        self.nx = nx
        self.controller_index = controller_index
        self.running_automations = {}
        self.stop_flags = {}
    
    def is_running(self, automation_name):
        """Check if an automation is currently running"""
        return automation_name in self.running_automations and self.running_automations[automation_name].is_alive()
    
    def start_automation(self, automation_name, automation_func):
        """Start an automation in a background thread"""
        if self.is_running(automation_name):
            return False
        
        stop_flag = threading.Event()
        self.stop_flags[automation_name] = stop_flag
        
        def wrapper():
            try:
                automation_func(self.nx, self.controller_index, stop_flag)
            except Exception as e:
                print(f"Automation {automation_name} error: {e}")
            finally:
                if automation_name in self.running_automations:
                    del self.running_automations[automation_name]
                if automation_name in self.stop_flags:
                    del self.stop_flags[automation_name]
        
        thread = threading.Thread(target=wrapper, daemon=True)
        thread.start()
        self.running_automations[automation_name] = thread
        return True
    
    def stop_automation(self, automation_name):
        """Stop a running automation"""
        if automation_name in self.stop_flags:
            self.stop_flags[automation_name].set()
            return True
        return False


def turbo_zl_a_automation(nx, controller_index, stop_flag):
    """Turbo ZL+A button combination automation"""
    print("[Turbo ZL+A] Starting automation...")
    time.sleep(5)  # Initial delay
    
    while not stop_flag.is_set():
        try:
            # Hold ZL for 0.5 seconds, then press A while ZL is still held
            def hold_zl_then_press_a():
                nx.press_buttons(controller_index, [nxbt.Buttons.ZL], down=0.6, up=0.0)
            
            # Start holding ZL in a thread
            zl_thread = threading.Thread(target=hold_zl_then_press_a, daemon=True)
            zl_thread.start()
            
            # Wait 0.5 seconds while ZL is being held
            time.sleep(0.5)
            
            # Now press A while ZL is still held
            nx.press_buttons(controller_index, [nxbt.Buttons.ZL, nxbt.Buttons.A], down=0.05, up=0.05)
            
            # Small delay before next iteration
            time.sleep(0.05)
        except Exception as e:
            print(f"[Turbo ZL+A] Error: {e}")
            break
    
    print("[Turbo ZL+A] Automation stopped")


def joystick_loop_automation(nx, controller_index, stop_flag):
    """Joystick loop automation: straight left, then straight right"""
    print("[Joystick Loop] Starting automation...")
    time.sleep(5)  # Initial delay
    
    # Press L button to reorient camera first
    print("[Joystick Loop] Pressing L to reorient camera...")
    try:
        nx.press_buttons(controller_index, [nxbt.Buttons.L], down=0.1, up=0.1)
        time.sleep(0.5)  # Brief pause after L press
    except Exception as e:
        print(f"[Joystick Loop] Error pressing L: {e}")
    
    duration = 10.0  # Fixed 10 seconds per direction
    
    while not stop_flag.is_set():
        try:
            # Hold directly left on left joystick
            # x = -100 (left), y = 0 (no vertical movement)
            print(f"[Joystick Loop] Holding directly left for {duration}s...")
            nx.tilt_stick(controller_index, nxbt.Sticks.LEFT_STICK, x=-100, y=0, tilted=duration, released=0.0)
            
            if stop_flag.is_set():
                break
            
            # Hold directly right on left joystick
            # x = 100 (right), y = 0 (no vertical movement)
            print(f"[Joystick Loop] Holding directly right for {duration}s...")
            nx.tilt_stick(controller_index, nxbt.Sticks.LEFT_STICK, x=100, y=0, tilted=duration, released=0.0)
        except Exception as e:
            print(f"[Joystick Loop] Error: {e}")
            break
    
    print("[Joystick Loop] Automation stopped")


def joystick_up_down_automation(nx, controller_index, stop_flag):
    """Joystick up/down automation: straight up, then straight down"""
    print("[Joystick Up/Down] Starting automation...")
    time.sleep(5)  # Initial delay
    
    # Press L button to reorient camera first
    print("[Joystick Up/Down] Pressing L to reorient camera...")
    try:
        nx.press_buttons(controller_index, [nxbt.Buttons.L], down=0.1, up=0.1)
        time.sleep(0.5)  # Brief pause after L press
    except Exception as e:
        print(f"[Joystick Up/Down] Error pressing L: {e}")
    
    duration = 10.0  # Fixed 10 seconds per direction
    
    while not stop_flag.is_set():
        try:
            # Hold directly up on left joystick
            # x = 0 (no horizontal movement), y = -100 (up)
            print(f"[Joystick Up/Down] Holding directly up for {duration}s...")
            nx.tilt_stick(controller_index, nxbt.Sticks.LEFT_STICK, x=0, y=-100, tilted=duration, released=0.0)
            
            if stop_flag.is_set():
                break
            
            # Hold directly down on left joystick
            # x = 0 (no horizontal movement), y = 100 (down)
            print(f"[Joystick Up/Down] Holding directly down for {duration}s...")
            nx.tilt_stick(controller_index, nxbt.Sticks.LEFT_STICK, x=0, y=100, tilted=duration, released=0.0)
        except Exception as e:
            print(f"[Joystick Up/Down] Error: {e}")
            break
    
    print("[Joystick Up/Down] Automation stopped")
