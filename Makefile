# =============================================================================
# MR1 Nanopore Reader ? Project Makefile
# =============================================================================

# Detect virtual environment Python if present
ifeq ($(OS),Windows_NT)
    VENV_PYTHON := $(wildcard .venv/Scripts/python.exe)
else
    VENV_PYTHON := $(wildcard .venv/bin/python)
endif

ifneq ($(VENV_PYTHON),)
    PYTHON ?= $(VENV_PYTHON)
else
    PYTHON ?= python
endif

VERSION ?= v1.0.0
BOARD ?= MR1

.PHONY: all rebuild rebuild-check back-propagate-pcb em-sim sim export export-cad export-kicad export-wiring export-firmware export-renders release-gerbers release-board check-sync manifest check test test-e2e clean help

all: export

rebuild:
	$(PYTHON) scripts/rebuild_all.py

rebuild-check:
	$(PYTHON) scripts/rebuild_all.py --check

back-propagate-pcb:
	bash scripts/back_propagate_pcb.sh

em-sim:
	$(PYTHON) simulations/em_board_analysis.py

sim:
	$(PYTHON) simulations/em_board_analysis.py
	$(PYTHON) simulations/guard_ring_electrostatics.py
	$(PYTHON) simulations/fluidic_dynamics_nanopore.py
	$(PYTHON) simulations/four_electrode_cell_simulation.py
	$(PYTHON) simulations/nanopore_electrokinetics.py
	$(PYTHON) simulations/opamp_signal_conditioning.py
	$(PYTHON) simulations/pore_dac_dynamics.py
	$(PYTHON) simulations/micropore_configuration_table.py
	$(PYTHON) simulations/flexure_living_hinge_fea.py
	$(PYTHON) simulations/gcode_toolpath_fea.py
	$(PYTHON) simulations/torque_cap_topology_optimization.py --export-stl exports/renders/torque_cap_optimized_arm.stl

export:
	$(PYTHON) scripts/export_manager.py --all

release-gerbers:
	$(PYTHON) scripts/export_manager.py --release-tag $(VERSION)

release-board:
	$(PYTHON) scripts/export_manager.py --release-board $(BOARD)

check-sync:
	$(PYTHON) scripts/export_manager.py --check-sync

export-cad:
	$(PYTHON) scripts/export_manager.py --cad

export-kicad:
	$(PYTHON) scripts/export_manager.py --kicad

export-kicad-3d:
	$(PYTHON) scripts/export_manager.py --kicad-3d

export-wiring:
	$(PYTHON) scripts/export_manager.py --wiring

export-firmware:
	$(PYTHON) scripts/export_manager.py --firmware

export-renders:
	$(PYTHON) scripts/export_manager.py --renders

manifest:
	$(PYTHON) scripts/export_manager.py --manifest

check:
	$(PYTHON) scripts/export_manager.py --check

test:
	$(PYTHON) run_tests.py

test-e2e:
	$(PYTHON) tests/test_exports_e2e.py

clean:
	git clean -fxd exports/ firmware/.pio/

help:
	@echo "MR1 Nanopore Reader — Build & Export Commands:"
	@echo "  make back-propagate-pcb Sync manual PCB changes to stack spec, regen interposer & footprints"
	@echo "  make em-sim          Run 2D substrate electrostatics and 3D BEM pogo pin EM simulation"
	@echo "  make sim             Run full physics and electromagnetic simulation suite"
	@echo "  make rebuild         One-shot rebuild: validate spec, sync footprints, check CAD, run tests"
	@echo "  make rebuild-check   CI check mode: verify no drift between spec, CAD, and footprint libraries"
	@echo "  make export          Export all deliverables (CAD, KiCad, Wiring, Firmware)"
	@echo "  make export-cad      Export 3D solids (STEP, STL) & 2D profiles (DXF)"
	@echo "  make export-kicad    Export KiCad Gerbers, Drill, POS, BOM, and PDF schematics"
	@echo "  make export-wiring   Export WireViz wiring harness and fluid tubing diagrams"
	@echo "  make export-firmware Compile and stage ESP32-S3 firmware binaries"
	@echo "  make release-gerbers Bundle release Gerbers into releases/\$$(VERSION)/"
	@echo "  make manifest        Generate exports/manifest.json with SHA-256 hashes"
	@echo "  make check           Verify that all indexed deliverables exist on disk"
	@echo "  make test            Run unit tests and CAD collision clearance checks"
	@echo "  make test-e2e        Run end-to-end deliverables validation test"
	@echo "  make clean           Remove generated build artifacts and staged exports"