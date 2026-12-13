> **Navigation:** [MR1 Root](../README.md) / tests

# Automated Test Suite & Verification Framework

Comprehensive multi-domain test framework covering 3D CAD geometry and collisions, golden STL dimensional bounds, KiCad DRC/ERC parity, firmware binary framing, formal proofs (Z3), SPICE simulations, and documentation integrity.

## Subdirectories & Navigation

- **Parent Directory:** [.. (Root)](../README.md)
- **Child Subdirectories:**
  - [e2e/](e2e/README.md)

## Related Subsystems & Cross-References

- [MR1 Root](../README.md)
- [E2E Tests](e2e/README.md)
- [CAD Source](../src/README.md)
- [Firmware](../MR1_firmware/README.md)
- [Scripts](../scripts/README.md)

## Directory File Manifest

| File | Type | Description |
| :--- | :--- | :--- |
| [golden_manifest.json](golden_manifest.json) | JSON Data / Config | Golden dimensional and bounding-box specifications for CAD and PCB models. |
| [test_cad_features.py](test_cad_features.py) | Python Script / Module | Verifies CAD parametric features, carrier frames, and legacy feature parity. |
| [test_circuit_simulation.py](test_circuit_simulation.py) | Python Script / Module | Automated SPICE circuit simulation assertions validating bandwidth, transimpedance, and weep interlock. |
| [test_connector_bounds.py](test_connector_bounds.py) | Python Script / Module | Verifies connector mounting dimensions and clearance bounds. |
| [test_daq_client.py](test_daq_client.py) | Python Script / Module | Unit tests for Python DAQ streaming client and binary packet decoding. |
| [test_docs_and_references.py](test_docs_and_references.py) | Python Script / Module | Automated test verifying that all directories have linked READMEs and all files are documented. |
| [test_exports_e2e.py](test_exports_e2e.py) | Python Script / Module | End-to-end deliverables validation asserting presence and integrity of all export artifacts. |
| [test_ffc_orientation.py](test_ffc_orientation.py) | Python Script / Module | Project asset: `test_ffc_orientation.py`. |
| [test_firmware_protocol.py](test_firmware_protocol.py) | Python Script / Module | Verifies binary framing, CRC-16 calculation, and DAC voltage mapping logic. |
| [test_flexure_fea.py](test_flexure_fea.py) | Python Script / Module | Validates finite element analysis of torque cap compliant living hinges. |
| [test_formal_proofs.py](test_formal_proofs.py) | Python Script / Module | Z3 theorem prover formal proofs of protocol framing, state machines, ESTOP, and geometry. |
| [test_four_electrode_cell.py](test_four_electrode_cell.py) | Python Script / Module | Verifies 4-electrode cell simulation physics and driven guard potential contours. |
| [test_geometry.py](test_geometry.py) | Python Script / Module | Validates CAD geometry generation and asserts 0 collisions across full assemblies. |
| [test_golden_stl_bounds.py](test_golden_stl_bounds.py) | Python Script / Module | Asserts that all generated solid bodies match golden bounding-box specifications. |
| [test_interposer_kicad.py](test_interposer_kicad.py) | Python Script / Module | Validates KiCad netlist, footprints, and DRC for the 4-electrode PTFE interposer. |
| [test_kicad_drc_erc.py](test_kicad_drc_erc.py) | Python Script / Module | Runs headless KiCad CLI DRC and ERC checks on Amplifier, Interposer, and Pump boards. |
| [test_kicad_library_validation.py](test_kicad_library_validation.py) | Python Script / Module | Validates footprint and symbol library consistency across all KiCad projects. |
| [test_legacy_parity.py](test_legacy_parity.py) | Python Script / Module | Verifies geometric parity between legacy models and active build123d models. |
| [test_multi_stage_casting_molds.py](test_multi_stage_casting_molds.py) | Python Script / Module | Validates multi-stage concentric mold dimensions and registration pins. |
| [test_openauto_cfd.py](test_openauto_cfd.py) | Python Script / Module | Verifies OpenAuto CFD co-design plugin and simulation boundary conditions. |
| [test_physics_and_simulations.py](test_physics_and_simulations.py) | Python Script / Module | Unit test suite for electrokinetic, fluidic, and electrostatic physics scripts. |
| [test_pump_firmware.py](test_pump_firmware.py) | Python Script / Module | Validates STM32 pump firmware protocol constants and packet checksums. |
| [test_pump_pcb.py](test_pump_pcb.py) | Python Script / Module | Comprehensive KiCad PCB validation for the Pump Controller & USB-PD Hub. |
| [test_run_python_script.py](test_run_python_script.py) | Python Script / Module | Tests venv wrapper script execution and PYTHONPATH resolution. |
| [test_signal_viewer_bundle.py](test_signal_viewer_bundle.py) | Python Script / Module | Verifies standalone HTML signal viewer bundle inlining and parity. |
| [test_spacers.py](test_spacers.py) | Python Script / Module | Validates CAD spacer dimensions, Delrin blocks, and pogo pin array fixtures. |
| [test_stack_consistency.py](test_stack_consistency.py) | Python Script / Module | Validates consistency between KiCad PCB pads, CAD models, and stack_spec.py. |
| [test_stack_spec.py](test_stack_spec.py) | Python Script / Module | Unit tests verifying stackup calculations, clearances, and driven guard rules in stack_spec.py. |
| [test_thread_profile.py](test_thread_profile.py) | Python Script / Module | Validates M75x8 thread profile dimensions, depth, and pitch. |
| [test_topology_optimization.py](test_topology_optimization.py) | Python Script / Module | Verifies topology optimization solver setup and convergence. |
| [test_version_sync.py](test_version_sync.py) | Python Script / Module | Project asset: `test_version_sync.py`. |
| [test_websocket_bridge.py](test_websocket_bridge.py) | Python Script / Module | Unit tests for WebSocket bridge server and frame batching logic. |

---
*Automated documentation check: This directory and its contents are verified by `tests/test_docs_and_references.py`.*
