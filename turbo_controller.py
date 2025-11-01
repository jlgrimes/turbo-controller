#!/usr/bin/env python3
"""
Turbo Controller Script for Nintendo Switch
Uses nxbt to create a controller and continuously press the A button.
"""

import nxbt
import time


def main():
    print("??  WARNING: nxbt will temporarily modify your Bluetooth configuration.")
    print("   Your Bluetooth mouse, keyboard, and other devices may disconnect.")
    print("   They should reconnect automatically after the script exits.\n")
    
    # Initialize nxbt
    nx = nxbt.Nxbt()
    
    print("Creating Nintendo Switch controller...")
    
    # Create a Pro Controller
    # If no adapter_path is specified, nxbt will use the first available adapter
    controller_index = nx.create_controller(nxbt.PRO_CONTROLLER)
    
    print(f"Controller created at index {controller_index}")
    
    # Check initial controller state
    state_info = nx.state.get(controller_index, {})
    print(f"Initial controller state: {state_info.get('state', 'unknown')}")
    print(f"Full state info: {state_info}")
    
    # Get available adapters
    try:
        adapters = nx.get_available_adapters()
        print(f"Available Bluetooth adapters: {adapters}")
    except Exception as e:
        print(f"Could not get adapters: {e}")
    
    print("\n" + "="*60)
    print("PAIRING INSTRUCTIONS:")
    print("="*60)
    print("1. On your Switch/Switch 2, go to:")
    print("   System Settings ? Controllers and Sensors ? Change Grip/Order")
    print("2. Press L+R on any connected controller to enter pairing mode")
    print("3. The Switch should detect 'Pro Controller'")
    print("4. Wait for pairing to complete")
    print("="*60)
    print("\nWaiting for Switch to pair...")
    print("(This will wait indefinitely until paired - press Ctrl+C to cancel)")
    print("\nDEBUG: Monitoring controller state (checking every 2 seconds)...")
    print("\n??  IMPORTANT FOR SWITCH 2:")
    print("   If state is 'connecting', you may need to:")
    print("   1. Make sure Switch 2 is in pairing mode (Change Grip/Order)")
    print("   2. Look for 'Pro Controller' on the Switch screen")
    print("   3. Select it and confirm pairing if prompted")
    print("   4. The Switch may require you to accept the pairing manually")
    print()
    
    # Monitor state while waiting
    import threading
    state_monitoring = True
    
    def monitor_state():
        last_state = None
        iteration = 0
        while state_monitoring:
            try:
                current_info = nx.state.get(controller_index, {})
                current_state = current_info.get('state', 'unknown')
                errors = current_info.get('errors', '')
                
                if current_state != last_state:
                    print(f"  [DEBUG] State: {last_state} ? {current_state}")
                    if errors:
                        print(f"  [DEBUG] Errors: {errors}")
                    last_state = current_state
                    iteration = 0
                elif current_state == 'connecting':
                    # If stuck in connecting, show periodic updates
                    iteration += 1
                    if iteration % 5 == 0:  # Every 10 seconds (5 * 2 seconds)
                        print(f"  [DEBUG] Still connecting... (iteration {iteration})")
                        if errors:
                            print(f"  [DEBUG] Errors: {errors}")
                time.sleep(2)
            except Exception as e:
                print(f"  [DEBUG] Monitor error: {e}")
                break
    
    monitor_thread = threading.Thread(target=monitor_state, daemon=True)
    monitor_thread.start()
    
    # Wait for the controller to be connected
    # This will block until the controller is connected to a Switch
    try:
        nx.wait_for_connection(controller_index)
        state_monitoring = False
        print("? Controller connected successfully!")
    except KeyboardInterrupt:
        print("\nPairing cancelled.")
        nx.remove_controller(controller_index)
        print("\nTroubleshooting tips:")
        print("- Make sure your Switch is close to your PC (within 3 feet)")
        print("- Try restarting Bluetooth: sudo systemctl restart bluetooth")
        print("- Switch 2 may not be fully supported - nxbt was designed for original Switch")
        return
    
    print("\nStarting turbo A button presses...")
    print("Press Ctrl+C to stop.")
    print("\nWaiting 5 seconds before starting (get your game ready!)...")
    time.sleep(5)
    print("Starting now!")
    
    try:
        # Continuously press ZL+A button combination
        while True:
            # Hold ZL for 0.5 seconds, then press A while ZL is still held
            # Use threading to hold ZL while we wait and then press A
            
            def hold_zl_then_press_a():
                # Start holding ZL (hold for 0.6 seconds total to ensure it stays held)
                nx.press_buttons(controller_index, [nxbt.Buttons.ZL], down=0.6, up=0.0)
            
            # Start holding ZL in a thread
            zl_thread = threading.Thread(target=hold_zl_then_press_a, daemon=True)
            zl_thread.start()
            
            # Wait 0.5 seconds while ZL is being held
            time.sleep(0.5)
            
            # Now press A while ZL is still held (ZL thread is still holding it)
            nx.press_buttons(controller_index, [nxbt.Buttons.ZL, nxbt.Buttons.A], down=0.05, up=0.05)
            
            # Small delay before next iteration
            time.sleep(0.05)
            
    except KeyboardInterrupt:
        print("\nStopping turbo controller...")
        nx.remove_controller(controller_index)
        print("Controller removed.")
        print("\nBluetooth configuration should be restored.")
        print("If your mouse/keyboard don't reconnect automatically, try:")
        print("  - Turning Bluetooth off and on again")
        print("  - Restarting the Bluetooth service: sudo systemctl restart bluetooth")
        print("Goodbye!")


if __name__ == "__main__":
    main()
