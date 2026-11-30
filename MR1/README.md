> **Navigation:** [MR1 Root](../README.md) / MR1

# MR1 Main Reader Controller Board

KiCad 10.0 project for the main 4-layer reader controller board. Integrates the ESP32-S3 microcontroller, dual MCP4822 DACs for bipolar transmembrane bias, ultra-low-noise power rails, and native USB-C telemetry streaming.

## Subdirectories & Navigation

- **Parent Directory:** [.. (Root)](../README.md)
- **Child Subdirectories:**
  - [PDF/](PDF/README.md)
  - [footprints/](footprints/README.md)
  - [footprints.pretty/](footprints.pretty/README.md)

## Related Subsystems & Cross-References

- [MR1 Root](../README.md)
- [Amplifier](../Amplifier/README.md)
- [Pump Board](../Pump/README.md)
- [MR1 Firmware](../MR1_firmware/README.md)
- [Wiring](../wiring/README.md)

## Directory File Manifest

| File | Type | Description |
| :--- | :--- | :--- |
| [Ignition.kicad_sch](Ignition.kicad_sch) | KiCad Schematic | Sub-schematic for system power-on, reset sequencing, and supervisor logic. |
| [Insturmentation.kicad_sch](Insturmentation.kicad_sch) | KiCad Schematic | Sub-schematic for precision instrumentation amplifier, ADC interface, and analog filtering. |
| [MR1.kicad_pcb](MR1.kicad_pcb) | KiCad PCB Layout | Main 4-layer PCB layout for the MR1 Reader Controller board. |
| [MR1.kicad_prl](MR1.kicad_prl) | KiCad Local Settings | KiCad PCB local settings and layer visibility presets. |
| [MR1.kicad_pro](MR1.kicad_pro) | KiCad Project Config | KiCad project configuration for the MR1 Reader Controller. |
| [MR1.kicad_sch](MR1.kicad_sch) | KiCad Schematic | Top-level schematic for the MR1 Reader Controller. |
| [Microcontroller.kicad_sch](Microcontroller.kicad_sch) | KiCad Schematic | Sub-schematic for ESP32-S3 WROOM microcontroller, flash, crystal, and GPIO breakout. |
| [Power.kicad_sch](Power.kicad_sch) | KiCad Schematic | Sub-schematic for ultra-low-noise linear power supplies, charge pump inverter, and LDO regulation. |
| [amplifier.kicad_pcb](amplifier.kicad_pcb) | KiCad PCB Layout | Secondary reference layout for the amplifier interface. |
| [amplifier.kicad_pro](amplifier.kicad_pro) | KiCad Project Config | Secondary project configuration for the amplifier interface. |
| [fp-lib-table](fp-lib-table) | Data / Config File | KiCad footprint library table linking project footprint libraries. |
| [sym-lib-table](sym-lib-table) | Data / Config File | KiCad symbol library table linking project symbol libraries. |

---
*Automated documentation check: This directory and its contents are verified by `tests/test_docs_and_references.py`.*
