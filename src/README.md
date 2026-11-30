> **Navigation:** [MR1 Root](../README.md) / src

# Parametric CAD Source (build123d)

Canonical parametric 3D CAD implementation for MR1 written in Python using `build123d`. Models the cartridge stack, housing bodies, lids, M75 torque cap with compliant flexures, resin casting molds, and 3D fluidic routing sweeps.

## Subdirectories & Navigation

- **Parent Directory:** [.. (Root)](../README.md)
- *No child subdirectories (leaf directory).*

## Related Subsystems & Cross-References

- [MR1 Root](../README.md)
- [Housing & Assembly](assembly.py)
- [Stack Spec](stack_spec.py)
- [Collision Checker](collision_check.py)
- [Casting SOP](../CASTING.md)
- [Tests](../tests/README.md)

## Directory File Manifest

| File | Type | Description |
| :--- | :--- | :--- |
| [adapters.py](adapters.py) | Python Script / Module | Parametric CAD models for Luer-lock fluidic bulkheads and threaded NPT adapters. |
| [assembly.py](assembly.py) | Python Script / Module | Full 3D CAD assembly orchestration, component positioning, and 3D spline fluidic routing sweeps (`get_tubing_routes`). |
| [cartridge.py](cartridge.py) | Python Script / Module | Parametric models of the flow cell cartridge stack: pusher plate, Delrin anvil, interposer, silicone gaskets, and nanopore wafer. |
| [collision_check.py](collision_check.py) | Python Script / Module | Automated 3D BREP collision detection, thread engagement verification, and component clearance analyzer. |
| [common.py](common.py) | Python Script / Module | Shared CAD helper utilities, geometric transformations, chamfers, fillets, and sketch primitives. |
| [connectors.py](connectors.py) | Python Script / Module | Parametric models for electrical and fluidic connectors: USB-C receptacles, JST XH headers, and Luer fittings. |
| [constants.py](constants.py) | Python Script / Module | Central repository of engineering dimensions, tolerances, thread pitches, and material properties. |
| [housing.py](housing.py) | Python Script / Module | Reader and pump enclosure bodies, base buckets, lids, mounting flanges, and foot indexing dimples. |
| [main.py](main.py) | Python Script / Module | Primary CAD command-line entry point for STEP/STL exports and interactive streaming to `ocp_viewer`. |
| [nanopore_wafer_mold.py](nanopore_wafer_mold.py) | Python Script / Module | Parametric two-part interlocking resin casting mold for casting silicone/PDMS flow cell gaskets. |
| [spacers.py](spacers.py) | Python Script / Module | Precision alignment shims, printed spacers, Delrin backing blocks, and pogo pin array fixtures. |
| [stack_spec.py](stack_spec.py) | Python Script / Module | Canonical geometric single-source-of-truth for cartridge stackup, pogo pin coordinates, and fluid ports. |
| [torque_cap.py](torque_cap.py) | Python Script / Module | M75x8 ratcheting torque limiter cap with 6 compliant PETG flexure arms providing ~0.5 N·m clamping torque. |

---
*Automated documentation check: This directory and its contents are verified by `tests/test_docs_and_references.py`.*
