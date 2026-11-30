> **Navigation:** [MR1 Root](../README.md) / Amplifier

# Cartridge Transimpedance Amplifier (Headstage)

KiCad 10.0 project for the ultra-low-noise Cartridge Amplifier board. Implements dual-route transimpedance readout (Route 1: LMP7721 10 GΩ; Route 2: OPA192/LTC6268 100 kΩ wideband), active driven guard shielding, 16-bit AD40xx SPI SAR ADC, and fluidic weep-sense leak detection.

## Subdirectories & Navigation

- **Parent Directory:** [.. (Root)](../README.md)
- **Child Subdirectories:**
  - [3dmodels/](3dmodels/README.md)
  - [docs/](docs/README.md)
  - [footprints/](footprints/README.md)
  - [footprints.pretty/](footprints.pretty/README.md)
  - [symbols/](symbols/README.md)
  - [tables/](tables/README.md)

## Related Subsystems & Cross-References

- [MR1 Root](../README.md)
- [Interposer](../Interposer/README.md)
- [MR1 Controller](../MR1/README.md)
- [MR1 Firmware](../MR1_firmware/README.md)
- [Simulations](../simulations/README.md)
- [Specs](../docs/DUAL_ROUTE_AMPLIFIER_NETLIST_BOM.md)

## Directory File Manifest

| File | Type | Description |
| :--- | :--- | :--- |
| [Amplifier.kicad_dru](Amplifier.kicad_dru) | KiCad Design Rules | KiCad design rules and constraints for 2-layer Rogers RO3003 high-frequency substrate. |
| [Amplifier.kicad_pcb](Amplifier.kicad_pcb) | KiCad PCB Layout | PCB layout of single-sided low-noise Cartridge Transimpedance Amplifier headstage. |
| [Amplifier.kicad_prl](Amplifier.kicad_prl) | KiCad Local Settings | Project asset: `Amplifier.kicad_prl`. |
| [Amplifier.kicad_pro](Amplifier.kicad_pro) | KiCad Project Config | KiCad project configuration and layer stackup definition. |
| [Amplifier.kicad_sch](Amplifier.kicad_sch) | KiCad Schematic | Top-level hierarchical schematic for the Cartridge Amplifier board. |
| [Amplifier_old.kicad_pcb](Amplifier_old.kicad_pcb) | KiCad PCB Layout | Project asset: `Amplifier_old.kicad_pcb`. |
| [Amplifier_old.kicad_prl](Amplifier_old.kicad_prl) | KiCad Local Settings | Project asset: `Amplifier_old.kicad_prl`. |
| [Amplifier_old.kicad_pro](Amplifier_old.kicad_pro) | KiCad Project Config | Project asset: `Amplifier_old.kicad_pro`. |
| [Amplifier_old.kicad_sch](Amplifier_old.kicad_sch) | KiCad Schematic | Project asset: `Amplifier_old.kicad_sch`. |
| [DAC.kicad_sch](DAC.kicad_sch) | KiCad Schematic | Sub-schematic for bias DAC filtering, reference buffering, and level shifting. |
| [DRC.rpt](DRC.rpt) | Data / Config File | Project asset: `DRC.rpt`. |
| [LIBRARY_VALIDATION_REPORT.md](LIBRARY_VALIDATION_REPORT.md) | Markdown Documentation | Audit report of KiCad symbol and footprint library parity. |
| [TIA.kicad_sch](TIA.kicad_sch) | KiCad Schematic | Sub-schematic for LMP7721 (Route 1) and OPA192/LTC6268 (Route 2) dual-path transimpedance amplifiers. |
| [fp-lib-table](fp-lib-table) | Data / Config File | KiCad footprint library table linking project footprint libraries. |
| [head_pcb.kicad_prl](head_pcb.kicad_prl) | KiCad Local Settings | Project asset: `head_pcb.kicad_prl`. |
| [init_pcb.kicad_prl](init_pcb.kicad_prl) | KiCad Local Settings | Project asset: `init_pcb.kicad_prl`. |
| [library_structure.yaml](library_structure.yaml) | YAML Specification | Declarative library schema and footprint category mapping. |
| [sym-lib-table](sym-lib-table) | Data / Config File | KiCad symbol library table linking project symbol libraries. |
| [test_diff.kicad_prl](test_diff.kicad_prl) | KiCad Local Settings | Project asset: `test_diff.kicad_prl`. |
| [test_refill.kicad_prl](test_refill.kicad_prl) | KiCad Local Settings | Project asset: `test_refill.kicad_prl`. |
| [test_single_pogo.kicad_prl](test_single_pogo.kicad_prl) | KiCad Local Settings | Project asset: `test_single_pogo.kicad_prl`. |
| [test_step.kicad_prl](test_step.kicad_prl) | KiCad Local Settings | Project asset: `test_step.kicad_prl`. |
| [test_wrl.kicad_prl](test_wrl.kicad_prl) | KiCad Local Settings | Project asset: `test_wrl.kicad_prl`. |
| [weep_sense.kicad_sch](weep_sense.kicad_sch) | KiCad Schematic | Sub-schematic for conductive weep moat fluid leakage detection and hardware interlock. |

---
*Automated documentation check: This directory and its contents are verified by `tests/test_docs_and_references.py`.*
