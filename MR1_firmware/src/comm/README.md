> **Navigation:** [MR1 Root](../../../README.md) / [MR1_firmware](../../README.md) / [src](../README.md) / comm

# MR1 Firmware Communication Subsystem

Drivers and protocols for high-speed USB CDC streaming, peristaltic pump UART framing, OpenDAQ streaming, and USB-C SBU auto-polarity detection.

## Subdirectories & Navigation

- **Parent Directory:** [.. (src)](../README.md)
- *No child subdirectories (leaf directory).*

## Related Subsystems & Cross-References

- [Parent (MR1_firmware/src)](../README.md)
- [HAL Subsystem](../hal/README.md)
- [Firmware Root](../../README.md)
- [MR1 Root](../../../README.md)

## Directory File Manifest

| File | Type | Description |
| :--- | :--- | :--- |
| [opendaq_stream.cpp](opendaq_stream.cpp) | C++ Source File | OpenDAQ streaming protocol client implementation. |
| [opendaq_stream.h](opendaq_stream.h) | C/C++ Header File | OpenDAQ streaming protocol header. |
| [pump_uart.cpp](pump_uart.cpp) | C++ Source File | Framed UART communication driver to the peristaltic pump module. |
| [pump_uart.h](pump_uart.h) | C/C++ Header File | Framed UART communication driver header. |
| [sbu_i2c_detect.cpp](sbu_i2c_detect.cpp) | C++ Source File | Dynamic USB-C Sideband Use (SBU) auto-polarity detection state machine. |
| [sbu_i2c_detect.h](sbu_i2c_detect.h) | C/C++ Header File | USB-C SBU auto-polarity detection header. |
| [usb_cdc_stream.cpp](usb_cdc_stream.cpp) | C++ Source File | High-speed USB CDC binary streaming driver with DMA buffer forwarding. |
| [usb_cdc_stream.h](usb_cdc_stream.h) | C/C++ Header File | High-speed USB CDC streaming driver header. |

---
*Automated documentation check: This directory and its contents are verified by `tests/test_docs_and_references.py`.*
