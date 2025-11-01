#!/bin/bash
# Check if the virtual controller is visible

echo "=========================================="
echo "Checking if virtual controller is visible"
echo "=========================================="
echo ""

echo "1. Check if controller appears in bluetoothctl scan..."
echo "   Run this command: sudo bluetoothctl scan on"
echo "   Look for 'Pro Controller' or devices with similar names"
echo ""

echo "2. Check system logs for nxbt activity..."
echo "   Run: sudo journalctl -f | grep -i bluetooth"
echo "   (This will show real-time Bluetooth events)"
echo ""

echo "3. Check if nxbt created a Bluetooth device..."
echo "   Run: sudo bluetoothctl devices"
echo ""

echo "4. Enable bluetoothctl agent to see pairing requests..."
echo "   Run these commands in bluetoothctl:"
echo "   sudo bluetoothctl"
echo "   agent on"
echo "   default-agent"
echo "   scan on"
echo ""

echo "IMPORTANT: The virtual controller may NOT appear in bluetoothctl"
echo "because nxbt creates it at a lower level. The Switch should still"
echo "be able to detect it when in pairing mode."
echo ""

read -p "Press Enter to start bluetoothctl with agent enabled..."

sudo bluetoothctl <<EOF
agent on
default-agent
scan on
EOF
