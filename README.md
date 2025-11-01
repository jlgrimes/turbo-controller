# Turbo Controller for Nintendo Switch

A Python script that uses nxbt to create a virtual Nintendo Switch controller and continuously presses the A button (turbo mode).

## Requirements

- Python 3.7+
- Bluetooth adapter (for nxbt to work)
- Linux system (nxbt requires Linux)

## Installation

1. Create and activate a virtual environment (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # On Linux/Mac
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Make sure you have a Bluetooth adapter connected and working.

## Usage

**Option 1: Use the launcher script (recommended):**
```bash
./turbo_attack.sh
```

**Option 2: Activate the virtual environment manually:**
```bash
source venv/bin/activate  # On Linux/Mac
python turbo_controller.py
```

3. The script will:
   - Create a virtual Pro Controller
   - Wait for you to pair it on your Switch (go to Controller Settings ? Change Grip/Order)
   - Once paired, continuously press the A button

4. Press `Ctrl+C` to stop the script and disconnect the controller.

## Notes

- The script uses a small delay (0.05 seconds) between button presses to avoid overwhelming the Switch
- You can adjust the timing by modifying the `time.sleep()` values in the script
- Make sure your Switch is in a state where it can detect controllers (e.g., on the home screen or in a game)

## Known Limitations

**?? Bluetooth Interference:** nxbt modifies the Linux Bluetooth stack (BlueZ) configuration, which can cause other Bluetooth devices (mouse, keyboard, headphones, etc.) to disconnect while the script is running. This is normal behavior and your devices should reconnect automatically after the script exits.

**?? Switch 2 Compatibility:** Based on [nxbt issue #186](https://github.com/Brikwerk/nxbt/issues/186), Switch 2 has **limited compatibility**:

- **Discovery Issue**: Switch 2 may not discover the virtual controller at all (controller won't appear in pairing menu)
- **Partial Support**: Some users report success with USB Bluetooth dongles (e.g., TP-Link UB500)
- **Manual Pairing**: When it does work, Switch 2 requires manual pairing acceptance in `bluetoothctl`
- **Status**: Switch 2 support is still being developed - nxbt was designed for original Switch

**Recommendation:** Use a USB/wired mouse and keyboard while running this script, as your Bluetooth input devices will disconnect during execution.

### Troubleshooting Pairing Issues

**For Original Switch:**
1. Make sure your Switch is close to your PC (within 3 feet)
2. Ensure the Switch is in pairing mode:
   - Go to System Settings ? Controllers and Sensors ? Change Grip/Order
   - Press L+R on any connected controller
3. Check Bluetooth adapter: `bluetoothctl list`
4. Restart Bluetooth: `sudo systemctl restart bluetooth`
5. Try running with sudo: `sudo ./turbo_attack.sh`

**For Switch 2 (If controller doesn't appear):**
1. **Try a USB Bluetooth dongle** - Some users report this works better (e.g., TP-Link UB500)
2. Run diagnostics: `sudo ./test_bluetooth.sh`
3. Check system logs: `sudo journalctl -f | grep -i bluetooth`
4. Verify nxbt works: `sudo nxbt test`
5. Keep Switch 2 very close (within 1-2 feet)
6. **Note**: If the controller never appears on Switch 2, this is a known compatibility issue

**For Switch 2 (If controller appears but won't connect):**
1. In a separate terminal, run: `sudo bluetoothctl`
2. Enable agent: `agent on` then `default-agent`
3. Watch for "Accept pairing (yes/no):" prompts and type `yes`
4. Or use: `./pair_helper.sh` (in another terminal while running the main script)

If devices don't reconnect automatically after stopping the script:
- Turn Bluetooth off and on again in your system settings
- Restart the Bluetooth service: `sudo systemctl restart bluetooth`
- Re-pair your devices if necessary
