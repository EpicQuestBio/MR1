> **Navigation:** [MR1 Root](../README.md) / scripts

# Automation, Build, DAQ & Export Scripts

Universal automation tooling for the MR1 project. Includes multi-domain export managers (`export_manager.py`), 100 kHz DAQ streaming client (`daq_client.py`), WebSocket bridge (`websocket_bridge.py`), footprint generators, and KiCad DRC runners.

## Subdirectories & Navigation

- **Parent Directory:** [.. (Root)](../README.md)
- *No child subdirectories (leaf directory).*

## Related Subsystems & Cross-References

- [MR1 Root](../README.md)
- [CAD Models](../src/README.md)
- [Firmware](../MR1_firmware/README.md)
- [Tests](../tests/README.md)
- [Simulations](../simulations/README.md)

## Directory File Manifest

| File | Type | Description |
| :--- | :--- | :--- |
| [back_propagate_pcb.sh](back_propagate_pcb.sh) | Shell Script | Bash utility to synchronize layout modifications back into CAD assemblies. |
| [backup_hardware.py](backup_hardware.py) | Python Script / Module | Hardware backup and snapshot script creating timestamped backups of all KiCad PCBs and schematics. |
| [build_amplifier_kicad.py](build_amplifier_kicad.py) | Python Script / Module | Scripted generator and layout builder for the Cartridge Amplifier board. |
| [build_interposer_kicad.py](build_interposer_kicad.py) | Python Script / Module | Automated generator for the 4-electrode PTFE interposer PCB in KiCad. |
| [build_interposer_symbols.py](build_interposer_symbols.py) | Python Script / Module | Automated generator for interposer schematic symbols. |
| [build_motor_drivers_sch.py](build_motor_drivers_sch.py) | Python Script / Module | Schematic generator for DRV8837C motor driver circuits. |
| [bundle_signal_viewer.py](bundle_signal_viewer.py) | Python Script / Module | Inlines and bundles signal viewer assets into a standalone single-file HTML deliverable. |
| [daq_client.py](daq_client.py) | Python Script / Module | High-performance Python client for acquiring continuous 100 kHz binary telemetry from MR1. |
| [export_all.js](export_all.js) | JavaScript Source | Node.js orchestrator running multi-domain project exports. |
| [export_all.sh](export_all.sh) | Shell Script | POSIX bash runner executing universal export pipeline. |
| [export_manager.py](export_manager.py) | Python Script / Module | Universal multi-domain export orchestrator managing CAD, KiCad, wiring, and firmware exports. |
| [generate_all_readmes.py](generate_all_readmes.py) | Python Script / Module | Generates and maintains interconnected README documentation and manifests across all repository directories. |
| [generate_board_zones.py](generate_board_zones.py) | Python Script / Module | KiCad automation script generating copper zones and ground planes. |
| [generate_footprint.py](generate_footprint.py) | Python Script / Module | Regenerates pogo-pin arrays, guard rings, and fluid-overlay footprints with exact coordinates. |
| [generate_pump_pcb.py](generate_pump_pcb.py) | Python Script / Module | Generates and routes the 4-layer Pump Controller PCB programmatically. |
| [hybrid_route.py](hybrid_route.py) | Python Script / Module | Hybrid router combining Freerouting autorouting with custom DRC constraints. |
| [install_libraries.js](install_libraries.js) | JavaScript Source | Node.js utility to set up and configure external JS libraries. |
| [kicad_diff.py](kicad_diff.py) | Python Script / Module | Visual diff generator producing side-by-side and toggle GIF comparisons of PCB layers. |
| [lib_setup.js](lib_setup.js) | JavaScript Source | Library setup helper for Node environment. |
| [populate_pump_schematic.py](populate_pump_schematic.py) | Python Script / Module | Populates schematic symbols and netlists for the Pump Controller. |
| [rebuild_all.py](rebuild_all.py) | Python Script / Module | Master build script orchestrating full rebuild of CAD models and deliverables. |
| [render_flythrough.py](render_flythrough.py) | Python Script / Module | PyVista 1080p photorealistic renderer producing 3D flythrough animations and orbits. |
| [render_flythrough.sh](render_flythrough.sh) | Shell Script | Project asset: `render_flythrough.sh`. |
| [render_openscad_animation.py](render_openscad_animation.py) | Python Script / Module | Renders legacy OpenSCAD frame sequences and turntable animations. |
| [route_mr1_pcb.py](route_mr1_pcb.py) | Python Script / Module | Automated trace routing script for MR1 controller board. |
| [run_e2e_tests.sh](run_e2e_tests.sh) | Shell Script | POSIX bash runner executing end-to-end integration tests. |
| [run_em_analysis.sh](run_em_analysis.sh) | Shell Script | Executes electromagnetic field and crosstalk analysis scripts. |
| [run_python.sh](run_python.sh) | Shell Script | Venv wrapper script ensuring correct PYTHONPATH and virtual environment execution. |
| [setup_hybrid_router.sh](setup_hybrid_router.sh) | Shell Script | Configures Java and Freerouting dependencies for automated PCB routing. |
| [sync_hardware_versions.py](sync_hardware_versions.py) | Python Script / Module | Project asset: `sync_hardware_versions.py`. |
| [update_u18_max6070.py](update_u18_max6070.py) | Python Script / Module | Component migration utility updating MAX6070 voltage reference footprint and pinout. |
| [verify_datasheets.py](verify_datasheets.py) | Python Script / Module | Datasheet verification audit script checking all active components against catalog records. |
| [websocket_bridge.py](websocket_bridge.py) | Python Script / Module | WebSocket bridge translating USB CDC binary frames into browser-compatible float32 telemetry. |

---
*Automated documentation check: This directory and its contents are verified by `tests/test_docs_and_references.py`.*
