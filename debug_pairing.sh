#!/bin/bash
# Enhanced debugging script for pairing issues

echo "=========================================="
echo "Pairing Debug Helper"
echo "=========================================="
echo ""
echo "This script will help debug why pairing isn't working."
echo ""
echo "Run this in a separate terminal while your turbo controller script is running."
echo ""
read -p "Press Enter to start monitoring..."

echo ""
echo "Step 1: Checking Bluetooth adapter..."
sudo bluetoothctl show

echo ""
echo "Step 2: Scanning for devices (including the virtual controller)..."
echo "Watch for 'Pro Controller' or similar devices"
echo "Press Ctrl+C after a few seconds to continue..."
timeout 10 sudo bluetoothctl scan on || true

echo ""
echo "Step 3: Listing all devices..."
sudo bluetoothctl devices

echo ""
echo "Step 4: Starting bluetoothctl interactive mode..."
echo "Type these commands:"
echo "  scan on          - Start scanning"
echo "  devices          - List devices"
echo "  info <MAC>       - Get info about a device"
echo "  pair <MAC>       - Try to pair manually"
echo "  quit             - Exit"
echo ""
echo "Press Enter to enter bluetoothctl..."
read

sudo bluetoothctl
