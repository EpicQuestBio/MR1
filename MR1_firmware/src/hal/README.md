> **Navigation:** [MR1 Root](../../../README.md) / [MR1_firmware](../../README.md) / [src](../README.md) / hal

# MR1 Firmware Hardware Abstraction Layer (HAL)

Low-level peripheral drivers: AD40xx SPI DMA ADC continuous sampling, MCP4822 dual-DAC transmembrane bias, and weep-sense conductive leak detection interlock.

## Subdirectories & Navigation

- **Parent Directory:** [.. (src)](../README.md)
- *No child subdirectories (leaf directory).*

## Related Subsystems & Cross-References

- [Parent (MR1_firmware/src)](../README.md)
- [Comm Subsystem](../comm/README.md)
- [Firmware Root](../../README.md)
- [MR1 Root](../../../README.md)

## Directory File Manifest

| File | Type | Description |
| :--- | :--- | :--- |
| [adc_ad40xx.cpp](adc_ad40xx.cpp) | C++ Source File | SPI DMA driver for Analog Devices AD40xx high-speed 16/18-bit SAR ADC. |
| [adc_ad40xx.h](adc_ad40xx.h) | C/C++ Header File | AD40xx SAR ADC driver header. |
| [dac_mcp4822.cpp](dac_mcp4822.cpp) | C++ Source File | SPI driver for dual MCP4822 12-bit DACs for transmembrane bias control. |
| [dac_mcp4822.h](dac_mcp4822.h) | C/C++ Header File | MCP4822 DAC driver header. |
| [leak_detector.cpp](leak_detector.cpp) | C++ Source File | Hardware interrupt and polling driver for conductive weep moat leak detection. |
| [leak_detector.h](leak_detector.h) | C/C++ Header File | Conductive weep moat leak detector header. |

---
*Automated documentation check: This directory and its contents are verified by `tests/test_docs_and_references.py`.*
