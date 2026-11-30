> **Navigation:** [MR1 Root](../README.md) / openscad-legacy

# openscad-legacy (FROZEN)

> **Deprecated. Kept for history only. Do not use it as a geometry reference.**

The active design is the `build123d` model in `src/`, driven by `src/stack_spec.py`
(pin map, coax rings, spacer stack, fluid ports). This directory is **not** part of
`make export`, `scripts/rebuild_all.py` or `run_tests.py`. Its geometry will drift and
may disagree with the current PCBs.

`scripts/export_all.js` refuses to run unless `MR1_ALLOW_LEGACY_SCAD=1` is set.
See `REFACTOR_PLAN.md` (P6).

## Subdirectories & Navigation

- **Parent Directory:** [.. (Root)](../README.md)
- **Child Subdirectories:**
  - [libraries/](libraries/README.md)
  - [modules/](modules/README.md)
  - [tests/](tests/README.md)

## Related Subsystems & Cross-References

- [MR1 Root](../README.md)
- [Primary CAD (src)](../src/README.md)
- [Modules](modules/README.md)
- [Tests](tests/README.md)

## Directory File Manifest

| File | Type | Description |
| :--- | :--- | :--- |
| [constants.scad](constants.scad) | OpenSCAD CAD Model | Legacy OpenSCAD engineering constants and geometric dimensions. |
| [mr1_nanopore_reader.scad](mr1_nanopore_reader.scad) | OpenSCAD CAD Model | Legacy OpenSCAD top-level assembly and rendering entry point. |
| [nanopore_wafer_mold.scad](nanopore_wafer_mold.scad) | OpenSCAD CAD Model | Legacy OpenSCAD casting mold model for silicone gaskets. |
| [test_handle.scad](test_handle.scad) | OpenSCAD CAD Model | Legacy OpenSCAD torque cap handle test script. |
| [test_render.scad](test_render.scad) | OpenSCAD CAD Model | Legacy OpenSCAD rendering test script. |
| [test_verify.scad](test_verify.scad) | OpenSCAD CAD Model | Legacy OpenSCAD geometric verification script. |

---
*Automated documentation check: This directory and its contents are verified by `tests/test_docs_and_references.py`.*
