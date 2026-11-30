> **Navigation:** [MR1 Root](../../../README.md) / [Pump_firmware](../../README.md) / [src](../README.md) / hal

# Pump Firmware Hardware Abstraction Layer (HAL)

Low-level drivers for Honeywell ABP1/ABP2 pressure sensors, DRV8837C motor drivers, STUSB4500 USB-PD controller, software bit-banged I2C, and optional TMC2209 steppers.

## Subdirectories & Navigation

- **Parent Directory:** [.. (src)](../README.md)
- *No child subdirectories (leaf directory).*

## Related Subsystems & Cross-References

- [Parent (Pump_firmware/src)](../README.md)
- [Comm Subsystem](../comm/README.md)
- [Firmware Root](../../README.md)
- [MR1 Root](../../../README.md)

## Directory File Manifest

| File | Type | Description |
| :--- | :--- | :--- |
| [abp2_pressure.cpp](abp2_pressure.cpp) | C++ Source File | I2C driver for Honeywell ABP1/ABP2 pressure sensors. |
| [abp2_pressure.h](abp2_pressure.h) | C/C++ Header File | Honeywell pressure sensor driver header. |
| [drv8837c_motor.cpp](drv8837c_motor.cpp) | C++ Source File | PWM velocity and directional driver for DRV8837C motor drivers. |
| [drv8837c_motor.h](drv8837c_motor.h) | C/C++ Header File | DRV8837C motor driver header. |
| [soft_i2c.cpp](soft_i2c.cpp) | C++ Source File | Software bit-banged I2C driver for STUSB4500 controller communication. |
| [soft_i2c.h](soft_i2c.h) | C/C++ Header File | Software bit-banged I2C driver header. |
| [stusb4500_pd.cpp](stusb4500_pd.cpp) | C++ Source File | USB Power Delivery negotiation driver capping VMOTOR at <= 9V. |
| [stusb4500_pd.h](stusb4500_pd.h) | C/C++ Header File | STUSB4500 USB-PD controller driver header. |
| [tmc2209_stepper.cpp](tmc2209_stepper.cpp) | C++ Source File | Optional TMC2209 stepper driver support for precision syringe pumps. |
| [tmc2209_stepper.h](tmc2209_stepper.h) | C/C++ Header File | TMC2209 stepper driver header. |

---
*Automated documentation check: This directory and its contents are verified by `tests/test_docs_and_references.py`.*
