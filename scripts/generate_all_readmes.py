#!/usr/bin/env python3
# Created by Lawrence R. Kincheloe III / Molecular Reality Corp (2026).
# Dedicated to the public domain under CC0 1.0 Universal (CC0-1.0).
# SPDX-License-Identifier: CC0-1.0

"""
generate_all_readmes.py

Generates and updates structured, interconnected README.md files for every
directory in the MR1 Nanopore Reader repository.
Ensures that all directories are linked together (preventing documentation staleness)
and every tracked file is referenced and documented.
"""

import os
import subprocess
import re

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

DIRECTORY_METADATA = {
    ".github": {
        "title": "GitHub Configuration",
        "description": "Continuous integration workflows, issue templates, and automated repository verification settings for MR1.",
        "related": ["[Root README](../README.md)", "[Tests](../tests/README.md)"]
    },
    ".github/workflows": {
        "title": "GitHub Actions CI/CD Workflows",
        "description": "Continuous integration workflows that automate linting, geometry checks, unit tests, and proof verification across all PRs and commits.",
        "related": ["[Parent (.github)](../README.md)", "[MR1 Root](../../README.md)", "[Tests](../../tests/README.md)"]
    },
    ".jules": {
        "title": "Agent Memory & Learnings",
        "description": "Persistent memory and operational notes captured across AI agent sessions. Preserves durable architectural discoveries and engineering decisions.",
        "related": ["[MR1 Root](../README.md)", "[AGENTS.md](../AGENTS.md)"]
    },
    "Amplifier": {
        "title": "Cartridge Transimpedance Amplifier (Headstage)",
        "description": "KiCad 10.0 project for the ultra-low-noise Cartridge Amplifier board. Implements dual-route transimpedance readout (Route 1: LMP7721 10 GΩ; Route 2: OPA192/LTC6268 100 kΩ wideband), active driven guard shielding, 16-bit AD40xx SPI SAR ADC, and fluidic weep-sense leak detection.",
        "related": ["[MR1 Root](../README.md)", "[Interposer](../Interposer/README.md)", "[MR1 Controller](../MR1/README.md)", "[MR1 Firmware](../MR1_firmware/README.md)", "[Simulations](../simulations/README.md)", "[Specs](../docs/DUAL_ROUTE_AMPLIFIER_NETLIST_BOM.md)"]
    },
    "Amplifier/3dmodels": {
        "title": "Amplifier 3D Component Models",
        "description": "3D VRML and STEP CAD models for electronic components mounted on the Cartridge Amplifier board (e.g., FPC horizontal connector and Mill-Max SMT pogo pins).",
        "related": ["[Parent (Amplifier)](../README.md)", "[MR1 Root](../../README.md)"]
    },
    "Amplifier/docs": {
        "title": "Amplifier Engineering Documentation",
        "description": "Dedicated engineering notes, design calculations, and layout guidelines for the analog headstage electronics.",
        "related": ["[Parent (Amplifier)](../README.md)", "[MR1 Root](../../README.md)", "[Docs Index](../../docs/README.md)"]
    },
    "Amplifier/footprints": {
        "title": "Amplifier KiCad Footprint Cache",
        "description": "KiCad footprint definitions and legacy library caches for amplifier components, pogo pins, and electrode interfaces.",
        "related": ["[Parent (Amplifier)](../README.md)", "[Pretty Footprints](../footprints.pretty/README.md)", "[MR1 Root](../../README.md)"]
    },
    "Amplifier/footprints.pretty": {
        "title": "Amplifier KiCad Pretty Footprints Library",
        "description": "Canonical KiCad `.kicad_mod` footprint library for the Cartridge Amplifier board. Includes Mill-Max SMT pogo pins, guard rings, fluid overlays, and FPC connectors.",
        "related": ["[Parent (Amplifier)](../README.md)", "[Symbols](../symbols/README.md)", "[Interposer Footprints](../../Interposer/footprints.pretty/README.md)", "[MR1 Root](../../README.md)"]
    },
    "Amplifier/symbols": {
        "title": "Amplifier KiCad Schematic Symbols",
        "description": "Custom schematic symbols for the Cartridge Amplifier board, including LMP7721 electrometer op-amp, AD40xx SAR ADC, and guarded pogo pin arrays.",
        "related": ["[Parent (Amplifier)](../README.md)", "[Footprints](../footprints.pretty/README.md)", "[MR1 Root](../../README.md)"]
    },
    "Amplifier/tables": {
        "title": "Amplifier Project Tables & Netlists",
        "description": "Pin tables, net mapping records, and BOM configuration tables for the cartridge amplifier board.",
        "related": ["[Parent (Amplifier)](../README.md)", "[MR1 Root](../../README.md)"]
    },
    "Interposer": {
        "title": "PTFE 4-Electrode Interposer Board",
        "description": "KiCad 10.0 project for the 4-electrode PTFE/Rogers flow cell interposer. Routes Working Sense (WS_CIS), Working Electrode (WE_POS), Reference (RE_TRANS), Counter (CE_GNDA), and active concentric guard rings around the nanopore flow cell with fluid pass-through ports H1–H4.",
        "related": ["[MR1 Root](../README.md)", "[Amplifier](../Amplifier/README.md)", "[CAD Stack Spec](../src/README.md)", "[4-Electrode Spec](../docs/INTERPOSER_FOUR_ELECTRODE_SPEC.md)"]
    },
    "Interposer/footprints.pretty": {
        "title": "Interposer KiCad Pretty Footprints Library",
        "description": "KiCad `.kicad_mod` footprints for the interposer board, featuring concentric circular and square electrode pads, guarded pogo targets, and fluidic pass-throughs.",
        "related": ["[Parent (Interposer)](../README.md)", "[Amplifier Footprints](../../Amplifier/footprints.pretty/README.md)", "[MR1 Root](../../README.md)"]
    },
    "Interposer/symbols": {
        "title": "Interposer KiCad Schematic Symbols",
        "description": "Schematic symbols representing the 4-electrode cell, concentric driven guards, and fluidic chamber interfaces.",
        "related": ["[Parent (Interposer)](../README.md)", "[MR1 Root](../../README.md)"]
    },
    "MR1": {
        "title": "MR1 Main Reader Controller Board",
        "description": "KiCad 10.0 project for the main 4-layer reader controller board. Integrates the ESP32-S3 microcontroller, dual MCP4822 DACs for bipolar transmembrane bias, ultra-low-noise power rails, and native USB-C telemetry streaming.",
        "related": ["[MR1 Root](../README.md)", "[Amplifier](../Amplifier/README.md)", "[Pump Board](../Pump/README.md)", "[MR1 Firmware](../MR1_firmware/README.md)", "[Wiring](../wiring/README.md)"]
    },
    "MR1/PDF": {
        "title": "MR1 Schematics & Plot PDF Exports",
        "description": "Complete exported multi-sheet schematic PDF and plot configuration files for the MR1 Main Reader Controller board.",
        "related": ["[Parent (MR1)](../README.md)", "[MR1 Root](../../README.md)"]
    },
    "MR1/footprints": {
        "title": "MR1 Controller Footprints Cache",
        "description": "KiCad footprint archives and backup symbols for the MR1 Main Reader Controller board.",
        "related": ["[Parent (MR1)](../README.md)", "[Pretty Footprints](../footprints.pretty/README.md)", "[MR1 Root](../../README.md)"]
    },
    "MR1/footprints.pretty": {
        "title": "MR1 Controller KiCad Pretty Footprints",
        "description": "KiCad `.kicad_mod` footprint models for reader board components, electrode interfaces, and wafer mounting recesses.",
        "related": ["[Parent (MR1)](../README.md)", "[MR1 Root](../../README.md)"]
    },
    "MR1_firmware": {
        "title": "MR1 Reader ESP32-S3 Firmware",
        "description": "Production C++ firmware targeting the ESP32-S3 dual-core microcontroller. Implements 100 kHz SPI DMA ADC continuous sampling on Core 1, Native USB CDC binary streaming, dual-DAC pore bias control, leak detection interlock, and embedded WebSocket oscilloscope on Core 0.",
        "related": ["[MR1 Root](../README.md)", "[MR1 Hardware](../MR1/README.md)", "[Pump Firmware](../Pump_firmware/README.md)", "[DAQ Streaming Spec](../docs/DAQ_STREAMING_SPEC.md)", "[DAQ Client](../scripts/README.md)"]
    },
    "MR1_firmware/include": {
        "title": "MR1 Firmware Header Includes",
        "description": "C/C++ header definitions for hardware pinout mapping (`pinout.h`), system configuration (`config.h`), and binary telemetry frame protocol structures (`protocol.h`).",
        "related": ["[Parent (MR1_firmware)](../README.md)", "[Source Files](../src/README.md)", "[MR1 Root](../../README.md)"]
    },
    "MR1_firmware/src": {
        "title": "MR1 Firmware Source Root",
        "description": "Root firmware source code containing `main.cpp` and subsystem modules for communication, hardware abstraction, and web services.",
        "related": ["[Parent (MR1_firmware)](../README.md)", "[Comm Subsystem](comm/README.md)", "[HAL Subsystem](hal/README.md)", "[Web Subsystem](web/README.md)", "[MR1 Root](../../README.md)"]
    },
    "MR1_firmware/src/comm": {
        "title": "MR1 Firmware Communication Subsystem",
        "description": "Drivers and protocols for high-speed USB CDC streaming, peristaltic pump UART framing, OpenDAQ streaming, and USB-C SBU auto-polarity detection.",
        "related": ["[Parent (MR1_firmware/src)](../README.md)", "[HAL Subsystem](../hal/README.md)", "[Firmware Root](../../README.md)", "[MR1 Root](../../../README.md)"]
    },
    "MR1_firmware/src/hal": {
        "title": "MR1 Firmware Hardware Abstraction Layer (HAL)",
        "description": "Low-level peripheral drivers: AD40xx SPI DMA ADC continuous sampling, MCP4822 dual-DAC transmembrane bias, and weep-sense conductive leak detection interlock.",
        "related": ["[Parent (MR1_firmware/src)](../README.md)", "[Comm Subsystem](../comm/README.md)", "[Firmware Root](../../README.md)", "[MR1 Root](../../../README.md)"]
    },
    "MR1_firmware/src/web": {
        "title": "MR1 Firmware Embedded Web Portal & Oscilloscope",
        "description": "Embedded AsyncWebServer, WebSocket oscilloscope server, and compressed HTML5 canvas oscilloscope assets served directly from ESP32 flash.",
        "related": ["[Parent (MR1_firmware/src)](../README.md)", "[Firmware Root](../../README.md)", "[Signal Viewer](../../../signal-viewer/README.md)", "[MR1 Root](../../../README.md)"]
    },
    "Pump": {
        "title": "Pump Controller & USB-PD Hub Board",
        "description": "KiCad 10.0 project for the 4-layer Pump Controller and USB-PD Power Hub board. Manages STUSB4500 USB-PD contract negotiation, dual DRV8837C peristaltic motor drivers, dual Honeywell ABP1 I2C pressure transducers, and high-speed USB 2.0 pass-through multiplexing.",
        "related": ["[MR1 Root](../README.md)", "[Pump Firmware](../Pump_firmware/README.md)", "[MR1 Controller](../MR1/README.md)", "[Wiring](../wiring/README.md)", "[Housing CAD](../src/README.md)"]
    },
    "Pump_firmware": {
        "title": "Pump Controller STM32 Firmware",
        "description": "Production C++ firmware for the STM32G431CBU6 microcontroller. Manages autonomous USB-PD negotiation (capping VMOTOR <= 9V), 20 kHz PWM motor velocity and direction control, real-time pressure telemetry, and SBU inter-board communication.",
        "related": ["[MR1 Root](../README.md)", "[Pump Board](../Pump/README.md)", "[MR1 Firmware](../MR1_firmware/README.md)", "[Fluidic Tubing](../wiring/README.md)"]
    },
    "Pump_firmware/include": {
        "title": "Pump Firmware Header Includes",
        "description": "Hardware pin assignments (`pinout.h`) and operating thresholds, PWM frequencies, and safety pressure limits (`config.h`) for the STM32 pump firmware.",
        "related": ["[Parent (Pump_firmware)](../README.md)", "[Source Files](../src/README.md)", "[MR1 Root](../../README.md)"]
    },
    "Pump_firmware/src": {
        "title": "Pump Firmware Source Root",
        "description": "Core STM32 application entry point (`main.cpp`) initializing FreeRTOS/bare-metal peripherals, safety watchdogs, and communication loops.",
        "related": ["[Parent (Pump_firmware)](../README.md)", "[Comm Subsystem](comm/README.md)", "[HAL Subsystem](hal/README.md)", "[MR1 Root](../../README.md)"]
    },
    "Pump_firmware/src/comm": {
        "title": "Pump Firmware Communication Subsystem",
        "description": "Inter-board communications over USB-C SBU lines (I2C slave mode / UART) linking the Pump Controller to the MR1 Reader.",
        "related": ["[Parent (Pump_firmware/src)](../README.md)", "[HAL Subsystem](../hal/README.md)", "[Firmware Root](../../README.md)", "[MR1 Root](../../../README.md)"]
    },
    "Pump_firmware/src/hal": {
        "title": "Pump Firmware Hardware Abstraction Layer (HAL)",
        "description": "Low-level drivers for Honeywell ABP1/ABP2 pressure sensors, DRV8837C motor drivers, STUSB4500 USB-PD controller, software bit-banged I2C, and optional TMC2209 steppers.",
        "related": ["[Parent (Pump_firmware/src)](../README.md)", "[Comm Subsystem](../comm/README.md)", "[Firmware Root](../../README.md)", "[MR1 Root](../../../README.md)"]
    },
    "datasheets": {
        "title": "Hardware Datasheets & Component Reference Models",
        "description": "Reference datasheets, 3D mechanical models, and technical specifications for third-party ICs, connectors, and cables used throughout MR1.",
        "related": ["[MR1 Root](../README.md)", "[Catalog](catalog/README.md)", "[Amplifier Datasheets](amplifier/README.md)", "[BOM](../BOM.md)"]
    },
    "datasheets/amplifier": {
        "title": "Amplifier Component Datasheets",
        "description": "Manufacturer technical datasheets for analog front-end semiconductors: LMP7721, AD4007, ADA4940, OPA2192, LTC6268, MAX6070, and LP5907.",
        "related": ["[Parent (datasheets)](../README.md)", "[Amplifier Hardware](../../Amplifier/README.md)", "[MR1 Root](../../README.md)"]
    },
    "datasheets/catalog": {
        "title": "Datasheet Catalog & Metadata",
        "description": "Machine-readable catalog metadata (`index.json`) mapping electronic parts to manufacturers, package styles, and PDF reference files.",
        "related": ["[Parent (datasheets)](../README.md)", "[MR1 Root](../../README.md)", "[BOM](../../BOM.md)"]
    },
    "docs": {
        "title": "MR1 Engineering Specifications & Documentation",
        "description": "Comprehensive engineering specifications, assembly standard operating procedures (SOP), streaming protocols, co-design reports, and casting instructions.",
        "related": ["[MR1 Root](../README.md)", "[Archive](archive/README.md)", "[BOM](../BOM.md)", "[Casting SOP](../CASTING.md)", "[Exports Catalog](../EXPORTS.md)"]
    },
    "docs/archive": {
        "title": "Archived Engineering Documentation & Assets",
        "description": "Historical documentation diagrams, earlier revision stack layup drawings, and superseded system schematics preserved for reference.",
        "related": ["[Parent (docs)](../README.md)", "[MR1 Root](../../README.md)"]
    },
    "openscad-legacy": {
        "title": "Legacy OpenSCAD CAD Port (Frozen)",
        "description": "Historical OpenSCAD parametric CAD model. Kept frozen for historical reference; the primary and canonical model is the build123d implementation in `src/`.",
        "related": ["[MR1 Root](../README.md)", "[Primary CAD (src)](../src/README.md)", "[Modules](modules/README.md)", "[Tests](tests/README.md)"]
    },
    "openscad-legacy/libraries": {
        "title": "Legacy OpenSCAD External Libraries",
        "description": "External OpenSCAD library submodules (e.g., BOSL2 Belfry OpenScad Library v2) used by the legacy CAD port.",
        "related": ["[Parent (openscad-legacy)](../README.md)", "[MR1 Root](../../README.md)"]
    },
    "openscad-legacy/modules": {
        "title": "Legacy OpenSCAD CAD Modules",
        "description": "Frozen OpenSCAD parametric component definitions for cartridge stacks, housing enclosures, torque caps, and fluidic adapters.",
        "related": ["[Parent (openscad-legacy)](../README.md)", "[Primary CAD (src)](../../src/README.md)", "[MR1 Root](../../README.md)"]
    },
    "openscad-legacy/tests": {
        "title": "Legacy OpenSCAD Validation Scripts",
        "description": "Historical OpenSCAD script-level sanity checks for gasket planning, pump configuration, and PCB clearances.",
        "related": ["[Parent (openscad-legacy)](../README.md)", "[Automated Tests](../../tests/README.md)", "[MR1 Root](../../README.md)"]
    },
    "plugins": {
        "title": "MR1 Tooling Plugins & Extensions",
        "description": "KiCad action plugins and OpenAuto simulation integration scripts connecting ECAD layouts directly to computational fluid dynamics (CFD) workflows.",
        "related": ["[MR1 Root](../README.md)", "[OpenAuto CFD Spec](../docs/OPENAUTO_CFD.md)", "[Scripts](../scripts/README.md)"]
    },
    "releases": {
        "title": "Manufacturing Releases & Archives",
        "description": "Packaged production deliverables, zipped Gerber fab packs, bill of materials CSVs, schematic PDFs, and SHA-256 verification manifests.",
        "related": ["[MR1 Root](../README.md)", "[v1.0.0-rc1](v1.0.0-rc1/README.md)", "[Exports Catalog](../EXPORTS.md)"]
    },
    "releases/v1.0.0-rc1": {
        "title": "Release Candidate v1.0.0-rc1 Deliverables",
        "description": "Official fabrication release package v1.0.0-rc1 containing complete Gerbers, drill files, BOMs, schematics, and SHA-256 checksums for all four PCB designs.",
        "related": ["[Parent (releases)](../README.md)", "[MR1 Root](../../README.md)", "[Exports Catalog](../../EXPORTS.md)"]
    },
    "renders": {
        "title": "MR1 3D Renders & Showcase Animations",
        "description": "High-fidelity photorealistic renders, 1080p exploded-view flythrough animations, and reverse-explosion showcases of the assembled MR1 flow cell and reader.",
        "related": ["[MR1 Root](../README.md)", "[Visual Diffs](diff/README.md)", "[CAD Assembly](../src/README.md)", "[Render Scripts](../scripts/README.md)"]
    },
    "renders/diff": {
        "title": "PCB Revision Visual Diffs",
        "description": "High-resolution visual difference crops, highlighted overlays, and toggle GIFs tracking copper layer and silk modifications across PCB revisions.",
        "related": ["[Parent (renders)](../README.md)", "[Amplifier Board](../../Amplifier/README.md)", "[MR1 Root](../../README.md)"]
    },
    "scripts": {
        "title": "Automation, Build, DAQ & Export Scripts",
        "description": "Universal automation tooling for the MR1 project. Includes multi-domain export managers (`export_manager.py`), 100 kHz DAQ streaming client (`daq_client.py`), WebSocket bridge (`websocket_bridge.py`), footprint generators, and KiCad DRC runners.",
        "related": ["[MR1 Root](../README.md)", "[CAD Models](../src/README.md)", "[Firmware](../MR1_firmware/README.md)", "[Tests](../tests/README.md)", "[Simulations](../simulations/README.md)"]
    },
    "signal-viewer": {
        "title": "MR1 Real-Time Signal Viewer",
        "description": "Standalone, browser-based single-channel nanopore current visualizer and oscilloscope. Decodes 100 kHz binary telemetry frames over WebSocket in real time without compilation steps.",
        "related": ["[MR1 Root](../README.md)", "[WebSocket Bridge](../scripts/README.md)", "[Source Files](src/README.md)", "[Unit Tests](tests/README.md)"]
    },
    "signal-viewer/src": {
        "title": "Signal Viewer JavaScript Source",
        "description": "Pure JavaScript client-side implementation: `app.js` (UI controls, canvas rendering, WebSocket connection) and `signal.js` (binary frame decoding and decimation).",
        "related": ["[Parent (signal-viewer)](../README.md)", "[Unit Tests](../tests/README.md)", "[MR1 Root](../../README.md)"]
    },
    "signal-viewer/tests": {
        "title": "Signal Viewer Unit Tests",
        "description": "Node.js unit tests verifying binary frame unpacking, microsecond timestamp rollover handling, decimation algorithms, and current conversions.",
        "related": ["[Parent (signal-viewer)](../README.md)", "[Source Files](../src/README.md)", "[MR1 Root](../../README.md)"]
    },
    "simulations": {
        "title": "Multiphysics, SPICE & FEA Simulations",
        "description": "Comprehensive scientific and physics simulations for MR1: single-molecule translocation electrokinetics, fluid dynamics, op-amp SPICE modeling, living hinge FEA, guard-ring electrostatics, and topology optimization.",
        "related": ["[MR1 Root](../README.md)", "[SPICE Models](spice_models/README.md)", "[Amplifier](../Amplifier/README.md)", "[CAD Models](../src/README.md)", "[Specs](../docs/README.md)"]
    },
    "simulations/spice_models": {
        "title": "SPICE Macromodels & Subcircuits",
        "description": "Analog semiconductor SPICE macromodels and simulation subcircuit netlists for LMP7721, OPA192, and nanopore equivalent circuit cells.",
        "related": ["[Parent (simulations)](../README.md)", "[Amplifier Hardware](../../Amplifier/README.md)", "[MR1 Root](../../README.md)"]
    },
    "src": {
        "title": "Parametric CAD Source (build123d)",
        "description": "Canonical parametric 3D CAD implementation for MR1 written in Python using `build123d`. Models the cartridge stack, housing bodies, lids, M75 torque cap with compliant flexures, resin casting molds, and 3D fluidic routing sweeps.",
        "related": ["[MR1 Root](../README.md)", "[Housing & Assembly](assembly.py)", "[Stack Spec](stack_spec.py)", "[Collision Checker](collision_check.py)", "[Casting SOP](../CASTING.md)", "[Tests](../tests/README.md)"]
    },
    "tests": {
        "title": "Automated Test Suite & Verification Framework",
        "description": "Comprehensive multi-domain test framework covering 3D CAD geometry and collisions, golden STL dimensional bounds, KiCad DRC/ERC parity, firmware binary framing, formal proofs (Z3), SPICE simulations, and documentation integrity.",
        "related": ["[MR1 Root](../README.md)", "[E2E Tests](e2e/README.md)", "[CAD Source](../src/README.md)", "[Firmware](../MR1_firmware/README.md)", "[Scripts](../scripts/README.md)"]
    },
    "tests/e2e": {
        "title": "End-to-End Integration Tests",
        "description": "Full end-to-end integration tests verifying cross-system workflows, including signal viewer bundle packaging and mock streaming DAQ pipeline.",
        "related": ["[Parent (tests)](../README.md)", "[Signal Viewer](../../signal-viewer/README.md)", "[MR1 Root](../../README.md)"]
    },
    "wiring": {
        "title": "WireViz Wiring & Tubing Specifications",
        "description": "Declarative WireViz specifications defining electrical harnesses (`reader_wiring.yaml`) and microfluidic tubing routing (`reader_tubing.yaml`) with automated graphical diagram generation.",
        "related": ["[MR1 Root](../README.md)", "[CAD Tubing Routing](../src/README.md)", "[Pump Board](../Pump/README.md)", "[MR1 Board](../MR1/README.md)"]
    }
}

FILE_DESCRIPTIONS = {
    # src
    "adapters.py": "Parametric CAD models for Luer-lock fluidic bulkheads and threaded NPT adapters.",
    "assembly.py": "Full 3D CAD assembly orchestration, component positioning, and 3D spline fluidic routing sweeps (`get_tubing_routes`).",
    "cartridge.py": "Parametric models of the flow cell cartridge stack: pusher plate, Delrin anvil, interposer, silicone gaskets, and nanopore wafer.",
    "collision_check.py": "Automated 3D BREP collision detection, thread engagement verification, and component clearance analyzer.",
    "common.py": "Shared CAD helper utilities, geometric transformations, chamfers, fillets, and sketch primitives.",
    "connectors.py": "Parametric models for electrical and fluidic connectors: USB-C receptacles, JST XH headers, and Luer fittings.",
    "constants.py": "Central repository of engineering dimensions, tolerances, thread pitches, and material properties.",
    "housing.py": "Reader and pump enclosure bodies, base buckets, lids, mounting flanges, and foot indexing dimples.",
    "main.py": "Primary CAD command-line entry point for STEP/STL exports and interactive streaming to `ocp_viewer`.",
    "nanopore_wafer_mold.py": "Parametric two-part interlocking resin casting mold for casting silicone/PDMS flow cell gaskets.",
    "spacers.py": "Precision alignment shims, printed spacers, Delrin backing blocks, and pogo pin array fixtures.",
    "stack_spec.py": "Canonical geometric single-source-of-truth for cartridge stackup, pogo pin coordinates, and fluid ports.",
    "torque_cap.py": "M75x8 ratcheting torque limiter cap with 6 compliant PETG flexure arms providing ~0.5 N·m clamping torque.",
    # Amplifier
    "Amplifier.kicad_dru": "KiCad design rules and constraints for 2-layer Rogers RO3003 high-frequency substrate.",
    "Amplifier.kicad_pcb": "PCB layout of single-sided low-noise Cartridge Transimpedance Amplifier headstage.",
    "Amplifier.kicad_pro": "KiCad project configuration and layer stackup definition.",
    "Amplifier.kicad_sch": "Top-level hierarchical schematic for the Cartridge Amplifier board.",
    "DAC.kicad_sch": "Sub-schematic for bias DAC filtering, reference buffering, and level shifting.",
    "LIBRARY_VALIDATION_REPORT.md": "Audit report of KiCad symbol and footprint library parity.",
    "TIA.kicad_sch": "Sub-schematic for LMP7721 (Route 1) and OPA192/LTC6268 (Route 2) dual-path transimpedance amplifiers.",
    "fp-lib-table": "KiCad footprint library table linking project footprint libraries.",
    "library_structure.yaml": "Declarative library schema and footprint category mapping.",
    "sym-lib-table": "KiCad symbol library table linking project symbol libraries.",
    "weep_sense.kicad_sch": "Sub-schematic for conductive weep moat fluid leakage detection and hardware interlock.",
    # Interposer
    "Interposer.kicad_dru": "Custom DRC keepout rule forbidding non-electrode tracks/vias inside the Cis and Trans fluid flow corridors.",
    "Interposer.kicad_pcb": "KiCad PCB layout of the 4-electrode PTFE interposer board (electrodes, guard rings, fluid holes H1–H4).",
    "Interposer.kicad_pro": "KiCad project configuration for the interposer.",
    "Interposer.kicad_sch": "Schematic for the 4-electrode interposer board.",
    "Interposer.kicad_sym": "KiCad symbol library containing interposer electrode and guard symbols.",
    # MR1
    "Ignition.kicad_sch": "Sub-schematic for system power-on, reset sequencing, and supervisor logic.",
    "Insturmentation.kicad_sch": "Sub-schematic for precision instrumentation amplifier, ADC interface, and analog filtering.",
    "MR1.kicad_pcb": "Main 4-layer PCB layout for the MR1 Reader Controller board.",
    "MR1.kicad_prl": "KiCad PCB local settings and layer visibility presets.",
    "MR1.kicad_pro": "KiCad project configuration for the MR1 Reader Controller.",
    "MR1.kicad_sch": "Top-level schematic for the MR1 Reader Controller.",
    "Microcontroller.kicad_sch": "Sub-schematic for ESP32-S3 WROOM microcontroller, flash, crystal, and GPIO breakout.",
    "Power.kicad_sch": "Sub-schematic for ultra-low-noise linear power supplies, charge pump inverter, and LDO regulation.",
    "amplifier.kicad_pcb": "Secondary reference layout for the amplifier interface.",
    "amplifier.kicad_pro": "Secondary project configuration for the amplifier interface.",
    "MR1.pdf": "Complete multi-sheet schematic PDF export of the MR1 Reader Controller board.",
    "MR1.plt": "Gerber/plot configuration file for the MR1 board.",
    "MR1.bak": "Backup archive of schematic / footprint library.",
    "MR1.kicad_sym": "KiCad symbol library for MR1 controller components.",
    # Pump
    "MCU_STM32.kicad_sch": "Sub-schematic for STM32G431CBU6 microcontroller, SWD header, crystal, and status LEDs.",
    "Motor_Drivers.kicad_sch": "Sub-schematic for dual DRV8837C low-voltage H-bridge motor drivers.",
    "Power_PD.kicad_sch": "Sub-schematic for STUSB4500 USB-PD controller, buck converter, and clean 5V load switch.",
    "Pressure_Sensors.kicad_sch": "Sub-schematic for dual Honeywell ABP1 I2C pressure transducers.",
    "Pump.kicad_dru": "KiCad design rules for the 4-layer pump controller board.",
    "Pump.kicad_pcb": "4-layer PCB layout for the Pump Controller & USB-PD Hub board.",
    "Pump.kicad_pro": "KiCad project configuration for the pump board.",
    "Pump.kicad_sch": "Top-level schematic for the Pump Controller & USB-PD Hub board.",
    "USB_Interconnect.kicad_sch": "Sub-schematic for dual USB-C ports, TS3USB30 multiplexer, and ESD protection.",
    # Firmware
    "platformio.ini": "PlatformIO build environment configuration and board definitions.",
    "config.h": "Firmware configuration constants, buffer sizes, operating thresholds, and parameters.",
    "pinout.h": "Hardware pin definitions matching KiCad schematic mappings.",
    "protocol.h": "Binary telemetry frame structures, packet sync words, and CRC-16 definitions.",
    "main.cpp": "Firmware application entry point, task initialization, and supervisor loop.",
    "opendaq_stream.cpp": "OpenDAQ streaming protocol client implementation.",
    "opendaq_stream.h": "OpenDAQ streaming protocol header.",
    "pump_uart.cpp": "Framed UART communication driver to the peristaltic pump module.",
    "pump_uart.h": "Framed UART communication driver header.",
    "sbu_i2c_detect.cpp": "Dynamic USB-C Sideband Use (SBU) auto-polarity detection state machine.",
    "sbu_i2c_detect.h": "USB-C SBU auto-polarity detection header.",
    "usb_cdc_stream.cpp": "High-speed USB CDC binary streaming driver with DMA buffer forwarding.",
    "usb_cdc_stream.h": "High-speed USB CDC streaming driver header.",
    "adc_ad40xx.cpp": "SPI DMA driver for Analog Devices AD40xx high-speed 16/18-bit SAR ADC.",
    "adc_ad40xx.h": "AD40xx SAR ADC driver header.",
    "dac_mcp4822.cpp": "SPI driver for dual MCP4822 12-bit DACs for transmembrane bias control.",
    "dac_mcp4822.h": "MCP4822 DAC driver header.",
    "leak_detector.cpp": "Hardware interrupt and polling driver for conductive weep moat leak detection.",
    "leak_detector.h": "Conductive weep moat leak detector header.",
    "web_portal.cpp": "Embedded AsyncWebServer and WebSocket oscilloscope server.",
    "web_portal.h": "Embedded web portal server header.",
    "web_ui_assets.h": "In-flash compressed HTML5/CSS/JavaScript single-page oscilloscope interface.",
    "sbu_link.cpp": "Inter-board communication link over USB-C SBU lines (I2C slave / UART).",
    "sbu_link.h": "SBU inter-board communication link header.",
    "abp2_pressure.cpp": "I2C driver for Honeywell ABP1/ABP2 pressure sensors.",
    "abp2_pressure.h": "Honeywell pressure sensor driver header.",
    "drv8837c_motor.cpp": "PWM velocity and directional driver for DRV8837C motor drivers.",
    "drv8837c_motor.h": "DRV8837C motor driver header.",
    "soft_i2c.cpp": "Software bit-banged I2C driver for STUSB4500 controller communication.",
    "soft_i2c.h": "Software bit-banged I2C driver header.",
    "stusb4500_pd.cpp": "USB Power Delivery negotiation driver capping VMOTOR at <= 9V.",
    "stusb4500_pd.h": "STUSB4500 USB-PD controller driver header.",
    "tmc2209_stepper.cpp": "Optional TMC2209 stepper driver support for precision syringe pumps.",
    "tmc2209_stepper.h": "TMC2209 stepper driver header.",
    # wiring
    "reader_wiring.yaml": "WireViz declarative specification for the MR1 electrical wiring harness.",
    "reader_tubing.yaml": "WireViz declarative specification for the MR1 microfluidic tubing routing.",
    # plugins
    "__init__.py": "Python package initializer.",
    "openauto_cfd_plugin.py": "KiCad action plugin connecting board layout to OpenAuto CFD multiphysics workflows.",
    # scripts
    "back_propagate_pcb.sh": "Bash utility to synchronize layout modifications back into CAD assemblies.",
    "backup_hardware.py": "Hardware backup and snapshot script creating timestamped backups of all KiCad PCBs and schematics.",
    "build_amplifier_kicad.py": "Scripted generator and layout builder for the Cartridge Amplifier board.",
    "build_interposer_kicad.py": "Automated generator for the 4-electrode PTFE interposer PCB in KiCad.",
    "build_interposer_symbols.py": "Automated generator for interposer schematic symbols.",
    "build_motor_drivers_sch.py": "Schematic generator for DRV8837C motor driver circuits.",
    "bundle_signal_viewer.py": "Inlines and bundles signal viewer assets into a standalone single-file HTML deliverable.",
    "daq_client.py": "High-performance Python client for acquiring continuous 100 kHz binary telemetry from MR1.",
    "export_all.js": "Node.js orchestrator running multi-domain project exports.",
    "export_all.sh": "POSIX bash runner executing universal export pipeline.",
    "export_manager.py": "Universal multi-domain export orchestrator managing CAD, KiCad, wiring, and firmware exports.",
    "generate_board_zones.py": "KiCad automation script generating copper zones and ground planes.",
    "generate_footprint.py": "Regenerates pogo-pin arrays, guard rings, and fluid-overlay footprints with exact coordinates.",
    "generate_pump_pcb.py": "Generates and routes the 4-layer Pump Controller PCB programmatically.",
    "hybrid_route.py": "Hybrid router combining Freerouting autorouting with custom DRC constraints.",
    "install_libraries.js": "Node.js utility to set up and configure external JS libraries.",
    "kicad_diff.py": "Visual diff generator producing side-by-side and toggle GIF comparisons of PCB layers.",
    "lib_setup.js": "Library setup helper for Node environment.",
    "populate_pump_schematic.py": "Populates schematic symbols and netlists for the Pump Controller.",
    "rebuild_all.py": "Master build script orchestrating full rebuild of CAD models and deliverables.",
    "render_flythrough.py": "PyVista 1080p photorealistic renderer producing 3D flythrough animations and orbits.",
    "render_openscad_animation.py": "Renders legacy OpenSCAD frame sequences and turntable animations.",
    "route_mr1_pcb.py": "Automated trace routing script for MR1 controller board.",
    "run_e2e_tests.sh": "POSIX bash runner executing end-to-end integration tests.",
    "run_em_analysis.sh": "Executes electromagnetic field and crosstalk analysis scripts.",
    "run_python.sh": "Venv wrapper script ensuring correct PYTHONPATH and virtual environment execution.",
    "setup_hybrid_router.sh": "Configures Java and Freerouting dependencies for automated PCB routing.",
    "update_u18_max6070.py": "Component migration utility updating MAX6070 voltage reference footprint and pinout.",
    "verify_datasheets.py": "Datasheet verification audit script checking all active components against catalog records.",
    "websocket_bridge.py": "WebSocket bridge translating USB CDC binary frames into browser-compatible float32 telemetry.",
    "generate_all_readmes.py": "Generates and maintains interconnected README documentation and manifests across all repository directories.",
    # simulations
    "amplifier_circuit_simulation.py": "SPICE circuit simulation verifying Route 1 and Route 2 frequency response, noise floor, and gain.",
    "em_board_analysis.py": "Electromagnetic board analysis script evaluating track parasitics and ground return paths.",
    "flexure_living_hinge_fea.py": "Finite element analysis (FEA) of torque cap compliant PETG flexures and living hinges.",
    "fluidic_dynamics_nanopore.py": "Computational fluid dynamics simulation of flow velocity, pressure drops, and shear in chambers.",
    "four_electrode_cell_simulation.py": "Electrokinetic simulation of 4-electrode cell potential distribution and driven guard isolation.",
    "gcode_toolpath_fea.py": "Toolpath and 3D printing thermal stress analysis for machined Delrin and printed parts.",
    "guard_ring_electrostatics.py": "Electrostatic field solver calculating leakage current suppression by active guard rings.",
    "kicad_spice_validator.py": "Direct netlist extraction and ngspice validation utility for KiCad schematics.",
    "micropore_configuration_table.py": "Parametric calculation table for micropore apertures across varied salt concentrations.",
    "nanopore_electrokinetics.py": "Poisson-Nernst-Planck simulation of ionic current and single-molecule translocation blockades.",
    "opamp_signal_conditioning.py": "Simulation of anti-aliasing filters, pole placements, and phase margin for analog stages.",
    "pore_dac_dynamics.py": "Dynamic simulation of DAC settling time, transmembrane step response, and voltage clamping.",
    "torque_cap_topology_optimization.py": "Topology optimization script optimizing stiffness-to-weight ratio of the torque limiter cap.",
    "mr1_amplifier_models.lib": "SPICE macromodels and subcircuits for LMP7721, OPA192, and nanopore cell.",
    # signal-viewer
    "index.html": "Main web page for the real-time MR1 Signal Viewer.",
    "standalone.html": "Bundled single-file standalone distribution of the signal viewer.",
    "styles.css": "CSS stylesheet for the dark-mode responsive oscilloscope interface.",
    "package.json": "Node.js package metadata for testing signal viewer components.",
    "app.js": "Main UI controller handling WebSocket telemetry, controls, and canvas rendering.",
    "signal.js": "Decoupled signal processing engine for frame unpacking, decimation, and unit scaling.",
    "signal.test.mjs": "Node.js unit test suite validating signal decoding and decimation algorithms.",
    # docs
    "ASSEMBLY_SOP.md": "Standard Operating Procedure (SOP) for mechanical, fluidic, and electrical assembly of the MR1 reader.",
    "DAQ_STREAMING_SPEC.md": "Technical specification for the 100 kHz binary USB CDC streaming protocol.",
    "DATASHEET_VERIFICATION_REPORT.md": "Audit report verifying all hardware parts against manufacturer datasheets.",
    "DESIGN_REVIEW_FABLE_VALIDATION_REPORT.md": "Comprehensive hardware design review and manufacturability validation report.",
    "DUAL_ROUTE_AMPLIFIER_NETLIST_BOM.md": "Point-to-point netlist, component tolerances, and manufacturer BOM for Route 1 & 2.",
    "ECO_WEEP_SENSE_BUFFER_INTERLOCK.md": "Engineering Change Order specification for fluidic weep moat safety interlock circuitry.",
    "INTERPOSER_FOUR_ELECTRODE_SPEC.md": "Engineering specification for Gamry 4-electrode topology and concentric driven guards.",
    "MICROPORE_NACL_CONFIGURATIONS.md": "Operational configuration matrix for 10 µm and 100 µm apertures across NaCl concentrations.",
    "MR1_DATA_EXCHANGE_SPEC.md": "Interface specification for inter-board communication via USB-C SBU lines.",
    "MULTI_STAGE_CONCENTRIC_CASTING_SPEC.md": "Specification for casting multi-stage concentric PDMS silicone flow cell gaskets.",
    "OPAMP_SIGNAL_CONDITIONING_SPEC.md": "Detailed specification of op-amp conditioning, gain-bandwidth calculations, and stability.",
    "OPENAUTO_CFD.md": "Documentation for OpenAuto CFD co-design, 3D visualizer, and KiCad action plugin.",
    "SIGNAL_LAYOUT_REVIEW.md": "Critical layout review of high-impedance sensitive nodes and active guard shielding.",
    "STACK_LAYUP.md": "Detailed mechanical stack layup diagram and layer thickness specifications.",
    "stack layup.svg": "Archived vector diagram illustrating cartridge stack layup and gasket arrangement.",
    # openscad-legacy
    "constants.scad": "Legacy OpenSCAD engineering constants and geometric dimensions.",
    "mr1_nanopore_reader.scad": "Legacy OpenSCAD top-level assembly and rendering entry point.",
    "nanopore_wafer_mold.scad": "Legacy OpenSCAD casting mold model for silicone gaskets.",
    "test_handle.scad": "Legacy OpenSCAD torque cap handle test script.",
    "test_render.scad": "Legacy OpenSCAD rendering test script.",
    "test_verify.scad": "Legacy OpenSCAD geometric verification script.",
    "cartridge.scad": "Legacy OpenSCAD cartridge stack model.",
    "common.scad": "Legacy OpenSCAD common utility functions.",
    "elbow_adapter.scad": "Legacy OpenSCAD 90-degree fluidic elbow adapter.",
    "housing_pump.scad": "Legacy OpenSCAD pump enclosure model.",
    "housing_reader.scad": "Legacy OpenSCAD reader enclosure model.",
    "threaded_adapter.scad": "Legacy OpenSCAD threaded fluidic adapter.",
    "torque_cap.scad": "Legacy OpenSCAD ratcheting torque limiter cap model.",
    "repro_colors.scad": "Legacy OpenSCAD test for color reproduction in renders.",
    "test_gasket_plan.scad": "Legacy OpenSCAD gasket dimension verification test.",
    "test_pump_config.scad": "Legacy OpenSCAD pump configuration test script.",
    "verify_pcb_clearance.scad": "Legacy OpenSCAD PCB clearance verification script.",
    # datasheets
    "LJX39-PP0.stl": "3D mechanical STL model for Luer bulkhead fitting.",
    "LJX39-PP0.stp": "3D STEP CAD model for Luer bulkhead fitting.",
    "XUNPU_FPC-05F-14PH15.pdf": "Datasheet for 14-pin 0.5mm pitch horizontal FPC connector.",
    "cat7-bulk-cables.pdf": "Cable datasheet for Cat7 high-speed shielded bulk cables.",
    "cat7-sf-bulk-white.pdf": "Specification sheet for Cat7 SF bulk white cable.",
    "fluke-cat7-sf-xx-white.pdf": "Fluke validation test report for Cat7 SF cables.",
    "superflat-catx-bulk-cables.pdf": "Datasheet for superflat shielded CatX cables.",
    "index.json": "Component datasheet index mapping part numbers to manufacturer specifications.",
    # tests
    "golden_manifest.json": "Golden dimensional and bounding-box specifications for CAD and PCB models.",
    "test_cad_features.py": "Verifies CAD parametric features, carrier frames, and legacy feature parity.",
    "test_circuit_simulation.py": "Automated SPICE circuit simulation assertions validating bandwidth, transimpedance, and weep interlock.",
    "test_connector_bounds.py": "Verifies connector mounting dimensions and clearance bounds.",
    "test_daq_client.py": "Unit tests for Python DAQ streaming client and binary packet decoding.",
    "test_exports_e2e.py": "End-to-end deliverables validation asserting presence and integrity of all export artifacts.",
    "test_firmware_protocol.py": "Verifies binary framing, CRC-16 calculation, and DAC voltage mapping logic.",
    "test_flexure_fea.py": "Validates finite element analysis of torque cap compliant living hinges.",
    "test_formal_proofs.py": "Z3 theorem prover formal proofs of protocol framing, state machines, ESTOP, and geometry.",
    "test_four_electrode_cell.py": "Verifies 4-electrode cell simulation physics and driven guard potential contours.",
    "test_geometry.py": "Validates CAD geometry generation and asserts 0 collisions across full assemblies.",
    "test_golden_stl_bounds.py": "Asserts that all generated solid bodies match golden bounding-box specifications.",
    "test_interposer_kicad.py": "Validates KiCad netlist, footprints, and DRC for the 4-electrode PTFE interposer.",
    "test_kicad_drc_erc.py": "Runs headless KiCad CLI DRC and ERC checks on Amplifier, Interposer, and Pump boards.",
    "test_kicad_library_validation.py": "Validates footprint and symbol library consistency across all KiCad projects.",
    "test_legacy_parity.py": "Verifies geometric parity between legacy models and active build123d models.",
    "test_multi_stage_casting_molds.py": "Validates multi-stage concentric mold dimensions and registration pins.",
    "test_openauto_cfd.py": "Verifies OpenAuto CFD co-design plugin and simulation boundary conditions.",
    "test_physics_and_simulations.py": "Unit test suite for electrokinetic, fluidic, and electrostatic physics scripts.",
    "test_pump_firmware.py": "Validates STM32 pump firmware protocol constants and packet checksums.",
    "test_pump_pcb.py": "Comprehensive KiCad PCB validation for the Pump Controller & USB-PD Hub.",
    "test_run_python_script.py": "Tests venv wrapper script execution and PYTHONPATH resolution.",
    "test_signal_viewer_bundle.py": "Verifies standalone HTML signal viewer bundle inlining and parity.",
    "test_spacers.py": "Validates CAD spacer dimensions, Delrin blocks, and pogo pin array fixtures.",
    "test_stack_consistency.py": "Validates consistency between KiCad PCB pads, CAD models, and stack_spec.py.",
    "test_stack_spec.py": "Unit tests verifying stackup calculations, clearances, and driven guard rules in stack_spec.py.",
    "test_thread_profile.py": "Validates M75x8 thread profile dimensions, depth, and pitch.",
    "test_topology_optimization.py": "Verifies topology optimization solver setup and convergence.",
    "test_websocket_bridge.py": "Unit tests for WebSocket bridge server and frame batching logic.",
    "test_docs_and_references.py": "Automated test verifying that all directories have linked READMEs and all files are documented.",
    "test_signal_viewer_e2e.py": "End-to-end integration test validating signal viewer bundle against live mock telemetry.",
    # Root
    ".gitignore": "Git ignore rules for build artifacts, virtual environments, backups, and transient files.",
    ".gitmodules": "Git submodule definitions (BOSL2 legacy library).",
    "AGENTS.md": "Authoritative guide and operational rules for AI agents navigating the MR1 codebase.",
    "BOM.md": "Comprehensive bill of materials with sourcing links for mechanical, fluidic, and electrical parts.",
    "CASTING.md": "Standard operating procedure for PDMS/silicone flow cell gasket casting and degassing.",
    "CITATION.cff": "Citation metadata for citing MR1 in academic research and publications.",
    "CODE_OF_CONDUCT.md": "Contributor Covenant v2.1 code of conduct.",
    "CONTRIBUTING.md": "Engineering guidelines, coding standards, and pull request workflow.",
    "EXPORTS.md": "Complete catalog of release deliverables and PCB fabrication ordering instructions.",
    "LICENSE": "CC0 1.0 Universal (CC0-1.0) Public Domain Dedication text.",
    "Makefile": "Universal Makefile automating testing, CAD exports, KiCad builds, and verification.",
    "PROJECT.md": "High-level architectural overview, design contracts, and subsystem status.",
    "README.md": "Master repository overview, quick start, architecture, documentation index, and directory map.",
    "REFACTOR_PLAN.md": "Architectural roadmap and milestone breakdown for CAD, firmware, and EDA refactoring.",
    "SECURITY.md": "Security vulnerability reporting policy and electrical isolation guidelines.",
    "TODO.md": "Project roadmap, completed milestones, and pending tasks.",
    "atlas.project.json": "Atlas system project configuration and hardware metadata.",
    "openauto.project.json": "Single-source-of-truth hardware manifest linking CAD, KiCad, and simulation domains.",
    "package.json": "Root Node.js package configuration for scripts and test harnesses.",
    "package-lock.json": "Pinned npm dependency tree lockfile.",
    "pyproject.toml": "Python package build metadata and dependencies.",
    "requirements.txt": "Pinned Python virtual environment dependencies.",
    "run_tests.py": "Primary test runner orchestrating all unit, formal proof, and integration test suites.",
    "setup_env.ps1": "PowerShell bootstrap environment setup script for Windows.",
    "setup_env.sh": "Bash bootstrap environment setup script for Linux and macOS.",
    "install.sh": "Installation script for dependencies and viewers."
}

def generate_breadcrumb(rel_dir):
    if rel_dir == ".":
        return ""
    parts = rel_dir.split(os.sep)
    depth = len(parts)
    root_link = ("../" * depth) + "README.md"
    crumbs = [f"[MR1 Root]({root_link})"]
    for i in range(len(parts) - 1):
        ancestor_path = ("../" * (depth - 1 - i)) + "README.md"
        crumbs.append(f"[{parts[i]}]({ancestor_path})")
    crumbs.append(parts[-1])
    return " / ".join(crumbs)

def get_file_type_and_desc(filename):
    ext = os.path.splitext(filename)[1].lower()
    type_map = {
        ".py": "Python Script / Module",
        ".cpp": "C++ Source File",
        ".h": "C/C++ Header File",
        ".sch": "KiCad Schematic",
        ".kicad_sch": "KiCad Schematic",
        ".pcb": "KiCad PCB Layout",
        ".kicad_pcb": "KiCad PCB Layout",
        ".kicad_pro": "KiCad Project Config",
        ".kicad_dru": "KiCad Design Rules",
        ".kicad_prl": "KiCad Local Settings",
        ".kicad_sym": "KiCad Symbol Library",
        ".kicad_mod": "KiCad Footprint",
        ".scad": "OpenSCAD CAD Model",
        ".md": "Markdown Documentation",
        ".yaml": "YAML Specification",
        ".yml": "YAML Specification",
        ".json": "JSON Data / Config",
        ".sh": "Shell Script",
        ".ps1": "PowerShell Script",
        ".html": "HTML Document",
        ".css": "CSS Stylesheet",
        ".js": "JavaScript Source",
        ".mjs": "JavaScript ES Module",
        ".wrl": "VRML 3D Model",
        ".stl": "STL 3D Mesh",
        ".stp": "STEP CAD Model",
        ".pdf": "PDF Document",
        ".plt": "KiCad Plot File",
        ".lib": "SPICE Simulation Library",
        ".txt": "Text Document",
        ".csv": "CSV Data / BOM",
        ".zip": "Zipped Release Archive"
    }
    ftype = type_map.get(ext, "Data / Config File")
    desc = FILE_DESCRIPTIONS.get(filename)
    if not desc:
        if filename.endswith(".kicad_mod"):
            desc = f"KiCad footprint definition for `{filename[:-10]}`."
        elif filename.endswith(".wrl"):
            desc = f"3D VRML model for `{filename[:-4]}`."
        elif filename.endswith(".pdf"):
            desc = f"Manufacturer reference datasheet or documentation: `{filename}`."
        elif filename.endswith(".gif") or filename.endswith(".webm"):
            desc = f"Rendered 3D visualization / animation asset: `{filename}`."
        elif filename.endswith(".png"):
            desc = f"Visual difference inspection crop: `{filename}`."
        else:
            desc = f"Project asset: `{filename}`."
    return ftype, desc

def format_subdirs_and_related(rel_dir, subdirs, related):
    lines = []
    lines.append("## Subdirectories & Navigation")
    lines.append("")
    if rel_dir != ".":
        parent = os.path.dirname(rel_dir)
        parent_link = "../README.md"
        parent_name = os.path.basename(parent) if parent else "Root"
        lines.append(f"- **Parent Directory:** [.. ({parent_name})]({parent_link})")
    
    if subdirs:
        lines.append("- **Child Subdirectories:**")
        for sub in sorted(subdirs):
            sub_readme = f"{sub}/README.md"
            lines.append(f"  - [{sub}/]({sub_readme})")
    else:
        lines.append("- *No child subdirectories (leaf directory).*")
    lines.append("")

    if related:
        lines.append("## Related Subsystems & Cross-References")
        lines.append("")
        for r in related:
            lines.append(f"- {r}")
        lines.append("")
    return lines

def format_file_manifest(files):
    lines = []
    lines.append("## Directory File Manifest")
    lines.append("")
    tracked_in_dir = [f for f in sorted(files) if f != "README.md"]
    if tracked_in_dir:
        lines.append("| File | Type | Description |")
        lines.append("| :--- | :--- | :--- |")
        for f in tracked_in_dir:
            ftype, desc = get_file_type_and_desc(f)
            lines.append(f"| [{f}]({f}) | {ftype} | {desc} |")
    else:
        lines.append("*No standalone files in this directory (subdirectories only).*")
    lines.append("")
    lines.append("---")
    lines.append("*Automated documentation check: This directory and its contents are verified by `tests/test_docs_and_references.py`.*")
    lines.append("")
    return lines

def generate_directory_readme(rel_dir, files, subdirs, existing_content=None):
    meta = DIRECTORY_METADATA.get(rel_dir, {
        "title": os.path.basename(rel_dir) if rel_dir != "." else "MR1 Root",
        "description": f"Directory `{rel_dir}` of the MR1 Nanopore Reader project.",
        "related": []
    })

    breadcrumb = generate_breadcrumb(rel_dir)
    title = meta["title"]
    description = meta["description"]
    related = meta.get("related", [])

    # If merging into existing rich markdown (e.g. Pump_firmware, MR1_firmware, openscad-legacy, signal-viewer)
    if existing_content and rel_dir in {"Pump_firmware", "MR1_firmware", "openscad-legacy", "signal-viewer"}:
        # Strip old breadcrumbs or old generated sections if re-running
        clean_content = re.sub(r"^> \*\*Navigation:\*\*.*?\n\n", "", existing_content, flags=re.DOTALL)
        clean_content = re.sub(r"## Subdirectories & Navigation.*?(?=\n## |\Z)", "", clean_content, flags=re.DOTALL)
        clean_content = re.sub(r"## Directory File Manifest.*?(?=\n## |\Z)", "", clean_content, flags=re.DOTALL)
        clean_content = re.sub(r"## Related Subsystems & Cross-References.*?(?=\n## |\Z)", "", clean_content, flags=re.DOTALL)
        clean_content = re.sub(r"---\n\*Automated documentation check:.*?\*\n?", "", clean_content, flags=re.DOTALL).strip()

        nav_lines = format_subdirs_and_related(rel_dir, subdirs, related)
        manifest_lines = format_file_manifest(files)

        output = []
        if breadcrumb:
            output.append(f"> **Navigation:** {breadcrumb}")
            output.append("")
        output.append(clean_content)
        output.append("")
        output.extend(nav_lines)
        output.extend(manifest_lines)
        return "\n".join(output)

    # Standard generated README
    lines = []
    if breadcrumb:
        lines.append(f"> **Navigation:** {breadcrumb}")
        lines.append("")

    lines.append(f"# {title}")
    lines.append("")
    lines.append(description)
    lines.append("")

    lines.extend(format_subdirs_and_related(rel_dir, subdirs, related))
    lines.extend(format_file_manifest(files))

    return "\n".join(lines)

def update_root_readme(root_files):
    root_readme_path = os.path.join(REPO_ROOT, "README.md")
    with open(root_readme_path, "r", encoding="utf-8") as fp:
        content = fp.read()

    subsystem_index = """
### Subsystem Directory Map & Documentation
Every directory in the MR1 repository includes an interconnected `README.md` and complete file manifest, continuously validated by `tests/test_docs_and_references.py`:

| Subsystem Directory | Domain | Description |
| :--- | :--- | :--- |
| [`src/`](src/README.md) | Parametric CAD (build123d) | Canonical 3D solid models, cartridge stack, housings, M75 torque cap, casting molds |
| [`Amplifier/`](Amplifier/README.md) | KiCad EDA (2-Layer) | Dual-route transimpedance amplifier (LMP7721 10 GΩ / OPA192 100 kΩ), AD40xx ADC |
| [`Interposer/`](Interposer/README.md) | KiCad EDA (2-Layer) | 4-electrode PTFE flow cell interface, active concentric guard rings, fluid ports H1–H4 |
| [`MR1/`](MR1/README.md) | KiCad EDA (4-Layer) | Main reader controller board, ESP32-S3 host, dual MCP4822 pore bias DACs, USB-C |
| [`Pump/`](Pump/README.md) | KiCad EDA (4-Layer) | Pump controller and USB-PD hub, STM32G431, dual DRV8837C drivers, pressure sensors |
| [`MR1_firmware/`](MR1_firmware/README.md) | ESP32-S3 Firmware | 100 kHz SPI DMA ADC continuous streaming, FreeRTOS dual-core tasks, web oscilloscope |
| [`Pump_firmware/`](Pump_firmware/README.md) | STM32 Firmware | Motor velocity/direction PWM control, pressure monitoring, autonomous USB-PD negotiation |
| [`wiring/`](wiring/README.md) | WireViz Specifications | Declarative harness specifications (`reader_wiring.yaml`) and fluidic tubing (`reader_tubing.yaml`) |
| [`simulations/`](simulations/README.md) | Multiphysics & SPICE | Single-molecule translocation, CFD fluidics, op-amp SPICE, flexure FEA, electrostatics |
| [`scripts/`](scripts/README.md) | Automation & DAQ Tooling | Universal multi-domain export manager, 100 kHz DAQ client, WebSocket bridge, PCB routers |
| [`tests/`](tests/README.md) | Verification Framework | Multi-domain automated test suite, CAD collision checks, formal proofs (Z3), doc verification |
| [`signal-viewer/`](signal-viewer/README.md) | Web Visualization | Zero-dependency browser-based real-time nanopore signal oscilloscope and visualizer |
| [`docs/`](docs/README.md) | System Specifications | Engineering specifications, DAQ streaming spec, assembly SOP, casting guidelines, reports |
| [`datasheets/`](datasheets/README.md) | Hardware References | Manufacturer datasheets, 3D component models, and component catalog index |
| [`plugins/`](plugins/README.md) | CAD/EDA Plugins | KiCad action plugins connecting board layout to OpenAuto CFD multiphysics workflows |
| [`renders/`](renders/README.md) | Visual Assets | Photorealistic 1080p exploded-view renders, turntable animations, and PCB visual diffs |
| [`releases/`](releases/README.md) | Release Packages | Official fabrication releases, zipped Gerbers, drill files, BOMs, and SHA256 checksums |
| [`openscad-legacy/`](openscad-legacy/README.md) | Legacy CAD (Frozen) | Historical OpenSCAD port kept for reference (superseded by `src/`) |
"""

    root_manifest_lines = [
        "### Root Repository File Manifest",
        "",
        "| File | Type | Description |",
        "| :--- | :--- | :--- |"
    ]
    tracked_root = [f for f in sorted(root_files) if f != "README.md"]
    for f in tracked_root:
        ftype, desc = get_file_type_and_desc(f)
        root_manifest_lines.append(f"| [{f}]({f}) | {ftype} | {desc} |")
    root_manifest = "\n".join(root_manifest_lines)

    combined_addition = subsystem_index.strip() + "\n\n" + root_manifest

    if "### Subsystem Directory Map & Documentation" in content:
        content = re.sub(r"### Subsystem Directory Map & Documentation.*?(?=\n## |\Z)", combined_addition, content, flags=re.DOTALL)
    else:
        target = "## Documentation Index\n"
        if target in content:
            content = content.replace(target, target + "\n" + combined_addition + "\n\n")
        else:
            content += "\n" + combined_addition + "\n"

    with open(root_readme_path, "w", encoding="utf-8") as fp:
        fp.write(content)
    print(f"Updated {root_readme_path} with Subsystem Directory Map and Root Manifest.")
    print(f"Updated {root_readme_path} with Subsystem Directory Map.")

def main():
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=REPO_ROOT).decode("utf-8", errors="surrogateescape").split("\0")
    tracked = [f for f in tracked if f and f != "openscad-legacy/libraries/BOSL2" and not f.startswith("q\x1b")]

    dirs_files = {}
    for f in tracked:
        d = os.path.dirname(f) or "."
        dirs_files.setdefault(d, []).append(os.path.basename(f))

    for extra in ["Amplifier/docs", "Amplifier/tables", "datasheets/amplifier", "releases", "releases/v1.0.0-rc1", ".github", "openscad-legacy/libraries"]:
        full = os.path.join(REPO_ROOT, extra)
        if os.path.isdir(full) and extra not in dirs_files:
            dirs_files[extra] = [f for f in os.listdir(full) if os.path.isfile(os.path.join(full, f)) and not f.startswith(".")]

    all_dirs = set(dirs_files.keys())
    for d in list(all_dirs):
        p = os.path.dirname(d)
        while p:
            all_dirs.add(p)
            p = os.path.dirname(p)
    all_dirs.add(".")

    subdirs_map = {d: [] for d in all_dirs}
    for d in all_dirs:
        if d == ".":
            continue
        parent = os.path.dirname(d) or "."
        subdirs_map.setdefault(parent, []).append(os.path.basename(d))

    print(f"Generating READMEs for {len(all_dirs)} directories...")

    for d in sorted(all_dirs):
        if d == ".":
            continue
        readme_path = os.path.join(REPO_ROOT, d, "README.md")
        files_in_dir = dirs_files.get(d, [])
        full_d = os.path.join(REPO_ROOT, d)
        if os.path.isdir(full_d):
            fs_files = [f for f in os.listdir(full_d) if os.path.isfile(os.path.join(full_d, f)) and not f.startswith(".")]
            for f in fs_files:
                if f not in files_in_dir:
                    files_in_dir.append(f)

        existing = None
        if os.path.exists(readme_path):
            with open(readme_path, "r", encoding="utf-8") as fp:
                existing = fp.read()

        content = generate_directory_readme(d, files_in_dir, subdirs_map.get(d, []), existing)
        with open(readme_path, "w", encoding="utf-8") as fp:
            fp.write(content)
        print(f"Wrote {readme_path}")

    update_root_readme(dirs_files.get(".", []))
    print("All directory README files successfully generated!")

if __name__ == "__main__":
    main()
