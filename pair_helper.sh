#!/bin/bash
# Helper script for Switch 2 manual pairing
# Based on findings from nxbt issue #186

echo "=========================================="
echo "Switch 2 Manual Pairing Helper"
echo "=========================================="
echo ""
echo "According to nxbt issue #186, Switch 2 requires manual pairing."
echo "This script will help you monitor the pairing process."
echo ""
echo "Steps:"
echo "1. Run your turbo controller script in another terminal"
echo "2. This script will monitor bluetoothctl for pairing requests"
echo "3. When you see 'Accept pairing (yes/no):', type 'yes'"
echo ""
echo "Press Enter to start monitoring..."
read

echo "Starting bluetoothctl monitoring..."
echo "Watch for 'Accept pairing (yes/no):' prompts"
echo ""

bluetoothctl