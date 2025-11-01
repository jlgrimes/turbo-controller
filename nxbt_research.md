# nxbt Research Summary

## Basic Information
- **Repository**: https://github.com/Brikwerk/nxbt
- **PyPI Version**: 0.1.4 (latest)
- **Stars**: 939
- **Description**: Control your Nintendo Switch through a website, terminal, or macro
- **Last Updated**: Repository updated October 30, 2025 (but last commits from 2023)

## Switch 2 Compatibility Status

### Open Issue #186: "Discussion about Switch 2"
- **Status**: OPEN (created Oct 30, 2025, still active)
- **Key Findings**:
  1. **Works but buggy**: One user (fperk) reported success on Raspberry Pi with USB dongle (TP-Link UB500)
  2. **No auto-pairing**: Switch 2 requires manual pairing acceptance (unlike Switch 1)
  3. **Requires manual intervention**: May need to accept pairing prompt in bluetoothctl

### User Reports
- User `fperk`: Got it working on RPi with USB dongle, but it's buggy
- User `typenoob`: Investigating - Switch 2 won't auto-pair like Switch 1

### Conclusion
- **Partially works** but requires manual pairing
- May need to accept pairing in bluetoothctl manually
- Development is ongoing (issue is active)
- No official Switch 2 support yet

## Recommendations
1. Try manual pairing acceptance in bluetoothctl
2. Use a USB Bluetooth dongle (some users report better success)
3. Monitor issue #186 for updates
4. May need to manually accept pairing prompts

