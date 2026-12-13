> **Navigation:** [MR1 Root](../README.md) / Interposer

# PTFE 4-Electrode Interposer Board

KiCad 10.0 project for the 4-electrode PTFE/Rogers flow cell interposer. Routes Working Sense (WS_CIS), Working Electrode (WE_POS), Reference (RE_TRANS), Counter (CE_GNDA), and active concentric guard rings around the nanopore flow cell with fluid pass-through ports H1–H4.

## Subdirectories & Navigation

- **Parent Directory:** [.. (Root)](../README.md)
- **Child Subdirectories:**
  - [footprints.pretty/](footprints.pretty/README.md)
  - [symbols/](symbols/README.md)

## Related Subsystems & Cross-References

- [MR1 Root](../README.md)
- [Amplifier](../Amplifier/README.md)
- [CAD Stack Spec](../src/README.md)
- [4-Electrode Spec](../docs/INTERPOSER_FOUR_ELECTRODE_SPEC.md)

## Directory File Manifest

| File | Type | Description |
| :--- | :--- | :--- |
| [Interposer.kicad_dru](Interposer.kicad_dru) | KiCad Design Rules | Custom DRC keepout rule forbidding non-electrode tracks/vias inside the Cis and Trans fluid flow corridors. |
| [Interposer.kicad_pcb](Interposer.kicad_pcb) | KiCad PCB Layout | KiCad PCB layout of the 4-electrode PTFE interposer board (electrodes, guard rings, fluid holes H1–H4). |
| [Interposer.kicad_prl](Interposer.kicad_prl) | KiCad Local Settings | Project asset: `Interposer.kicad_prl`. |
| [Interposer.kicad_pro](Interposer.kicad_pro) | KiCad Project Config | KiCad project configuration for the interposer. |
| [Interposer.kicad_sch](Interposer.kicad_sch) | KiCad Schematic | Schematic for the 4-electrode interposer board. |
| [Interposer_drc.json](Interposer_drc.json) | JSON Data / Config | Project asset: `Interposer_drc.json`. |
| [Interposer_edit.kicad_sch](Interposer_edit.kicad_sch) | KiCad Schematic | Project asset: `Interposer_edit.kicad_sch`. |
| [Interposer_test.kicad_prl](Interposer_test.kicad_prl) | KiCad Local Settings | Project asset: `Interposer_test.kicad_prl`. |
| [fp-lib-table](fp-lib-table) | Data / Config File | KiCad footprint library table linking project footprint libraries. |
| [fp-lib-table.bak](fp-lib-table.bak) | Data / Config File | Project asset: `fp-lib-table.bak`. |
| [sym-lib-table](sym-lib-table) | Data / Config File | KiCad symbol library table linking project symbol libraries. |

---
*Automated documentation check: This directory and its contents are verified by `tests/test_docs_and_references.py`.*
