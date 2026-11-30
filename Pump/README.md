> **Navigation:** [MR1 Root](../README.md) / Pump

# Pump Controller & USB-PD Hub Board

KiCad 10.0 project for the 4-layer Pump Controller and USB-PD Power Hub board. Manages STUSB4500 USB-PD contract negotiation, dual DRV8837C peristaltic motor drivers, dual Honeywell ABP1 I2C pressure transducers, and high-speed USB 2.0 pass-through multiplexing.

## Subdirectories & Navigation

- **Parent Directory:** [.. (Root)](../README.md)
- *No child subdirectories (leaf directory).*

## Related Subsystems & Cross-References

- [MR1 Root](../README.md)
- [Pump Firmware](../Pump_firmware/README.md)
- [MR1 Controller](../MR1/README.md)
- [Wiring](../wiring/README.md)
- [Housing CAD](../src/README.md)

## Directory File Manifest

| File | Type | Description |
| :--- | :--- | :--- |
| [MCU_STM32.kicad_sch](MCU_STM32.kicad_sch) | KiCad Schematic | Sub-schematic for STM32G431CBU6 microcontroller, SWD header, crystal, and status LEDs. |
| [Motor_Drivers.kicad_sch](Motor_Drivers.kicad_sch) | KiCad Schematic | Sub-schematic for dual DRV8837C low-voltage H-bridge motor drivers. |
| [Power_PD.kicad_sch](Power_PD.kicad_sch) | KiCad Schematic | Sub-schematic for STUSB4500 USB-PD controller, buck converter, and clean 5V load switch. |
| [Pressure_Sensors.kicad_sch](Pressure_Sensors.kicad_sch) | KiCad Schematic | Sub-schematic for dual Honeywell ABP1 I2C pressure transducers. |
| [Pump.kicad_dru](Pump.kicad_dru) | KiCad Design Rules | KiCad design rules for the 4-layer pump controller board. |
| [Pump.kicad_pcb](Pump.kicad_pcb) | KiCad PCB Layout | 4-layer PCB layout for the Pump Controller & USB-PD Hub board. |
| [Pump.kicad_prl](Pump.kicad_prl) | KiCad Local Settings | Project asset: `Pump.kicad_prl`. |
| [Pump.kicad_pro](Pump.kicad_pro) | KiCad Project Config | KiCad project configuration for the pump board. |
| [Pump.kicad_sch](Pump.kicad_sch) | KiCad Schematic | Top-level schematic for the Pump Controller & USB-PD Hub board. |
| [USB_Interconnect.kicad_sch](USB_Interconnect.kicad_sch) | KiCad Schematic | Sub-schematic for dual USB-C ports, TS3USB30 multiplexer, and ESD protection. |
| [~Pump.kicad_pro.lck](~Pump.kicad_pro.lck) | Data / Config File | Project asset: `~Pump.kicad_pro.lck`. |

---
*Automated documentation check: This directory and its contents are verified by `tests/test_docs_and_references.py`.*
