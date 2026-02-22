# tests/conftest.py
import sys
from unittest.mock import MagicMock

# Preemptively mock any hardware-related modules that might be imported elsewhere
# (even though current code doesn't use them, this ensures isolation)
hardware_modules = ["gpio", "smbus", "camera", "display", "board", "busio", "digitalio"]
for mod in hardware_modules:
    sys.modules[mod] = MagicMock()

# No fixtures needed beyond module mocking, but leaving structure for future use