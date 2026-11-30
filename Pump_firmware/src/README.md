> **Navigation:** [MR1 Root](../../README.md) / [Pump_firmware](../README.md) / src

# Pump Firmware Source Root

Core STM32 application entry point (`main.cpp`) initializing FreeRTOS/bare-metal peripherals, safety watchdogs, and communication loops.

## Subdirectories & Navigation

- **Parent Directory:** [.. (Pump_firmware)](../README.md)
- **Child Subdirectories:**
  - [comm/](comm/README.md)
  - [hal/](hal/README.md)

## Related Subsystems & Cross-References

- [Parent (Pump_firmware)](../README.md)
- [Comm Subsystem](comm/README.md)
- [HAL Subsystem](hal/README.md)
- [MR1 Root](../../README.md)

## Directory File Manifest

| File | Type | Description |
| :--- | :--- | :--- |
| [main.cpp](main.cpp) | C++ Source File | Firmware application entry point, task initialization, and supervisor loop. |

---
*Automated documentation check: This directory and its contents are verified by `tests/test_docs_and_references.py`.*
