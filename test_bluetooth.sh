#!/bin/bash
# Test Bluetooth adapter and check if controller is advertising

echo "=========================================="
echo "Bluetooth Adapter Diagnostic"
echo "=========================================="
echo ""

echo "1. Checking Bluetooth adapter status..."
sudo systemctl status bluetooth --no-pager | head -10
echo ""

echo "2. Listing Bluetooth adapters..."
sudo bluetoothctl list
echo ""

echo "3. Checking adapter power and discoverable state..."
sudo bluetoothctl show | grep -E "(Powered|Discoverable|Pairable)"
echo ""

echo "4. Checking system logs for Bluetooth errors (last 20 lines)..."
sudo journalctl -u bluetooth -n 20 --no-pager | tail -20
echo ""

echo "5. Checking for nxbt-related Bluetooth activity..."
sudo journalctl -u bluetooth --since "1 minute ago" --no-pager | grep -i -E "(nxbt|pro.*controller|advertising)" || echo "No nxbt activity found in recent logs"
echo ""

echo "=========================================="
echo "If the controller doesn't appear on Switch 2:"
echo "=========================================="
echo ""
echo "Possible issues:"
echo "1. Switch 2 may not support the same Bluetooth discovery protocol"
echo "2. The controller might be advertising but Switch 2 ignores it"
echo "3. MAC address filtering or compatibility issue"
echo ""
echo "Based on GitHub issue #186, some users had success with:"
echo "- USB Bluetooth dongles (e.g., TP-Link UB500)"
echo "- Different Bluetooth adapters"
echo "- Manual intervention in bluetoothctl"
echo ""
