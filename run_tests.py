# Created by Lawrence R. Kincheloe III / Molecular Reality Corp (2026).
# Dedicated to the public domain under CC0 1.0 Universal (CC0-1.0).
# SPDX-License-Identifier: CC0-1.0

import sys
import os
import unittest
import importlib.util

# Ensure repo root is first on sys.path
REPO_ROOT = os.path.abspath(os.path.dirname(__file__))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

if __name__ == '__main__':
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Load local test modules directly by path to prevent collision with site-packages 'tests'
    t1 = load_module('test_golden_stl_bounds', os.path.join(REPO_ROOT, 'tests', 'test_golden_stl_bounds.py'))
    suite.addTests(loader.loadTestsFromModule(t1))

    t2 = load_module('test_geometry', os.path.join(REPO_ROOT, 'tests', 'test_geometry.py'))
    suite.addTests(loader.loadTestsFromModule(t2))

    t3 = load_module('test_connector_bounds', os.path.join(REPO_ROOT, 'tests', 'test_connector_bounds.py'))
    suite.addTests(loader.loadTestsFromModule(t3))

    t4 = load_module('test_firmware_protocol', os.path.join(REPO_ROOT, 'tests', 'test_firmware_protocol.py'))
    suite.addTests(loader.loadTestsFromModule(t4))

    t5 = load_module('test_exports_e2e', os.path.join(REPO_ROOT, 'tests', 'test_exports_e2e.py'))
    suite.addTests(loader.loadTestsFromModule(t5))

    t6 = load_module('test_cad_features', os.path.join(REPO_ROOT, 'tests', 'test_cad_features.py'))
    suite.addTests(loader.loadTestsFromModule(t6))

    t7 = load_module('test_daq_client', os.path.join(REPO_ROOT, 'tests', 'test_daq_client.py'))
    suite.addTests(loader.loadTestsFromModule(t7))

    t8 = load_module('test_interposer_kicad', os.path.join(REPO_ROOT, 'tests', 'test_interposer_kicad.py'))
    suite.addTests(loader.loadTestsFromModule(t8))

    t9 = load_module('test_pump_firmware', os.path.join(REPO_ROOT, 'tests', 'test_pump_firmware.py'))
    suite.addTests(loader.loadTestsFromModule(t9))

    t10 = load_module('test_physics_and_simulations', os.path.join(REPO_ROOT, 'tests', 'test_physics_and_simulations.py'))
    suite.addTests(loader.loadTestsFromModule(t10))

    t11 = load_module('test_flexure_fea', os.path.join(REPO_ROOT, 'tests', 'test_flexure_fea.py'))
    suite.addTests(loader.loadTestsFromModule(t11))

    t12 = load_module('test_four_electrode_cell', os.path.join(REPO_ROOT, 'tests', 'test_four_electrode_cell.py'))
    suite.addTests(loader.loadTestsFromModule(t12))

    t13 = load_module('test_openauto_cfd', os.path.join(REPO_ROOT, 'tests', 'test_openauto_cfd.py'))
    suite.addTests(loader.loadTestsFromModule(t13))

    t14 = load_module('test_formal_proofs', os.path.join(REPO_ROOT, 'tests', 'test_formal_proofs.py'))
    suite.addTests(loader.loadTestsFromModule(t14))

    t15 = load_module('test_stack_spec', os.path.join(REPO_ROOT, 'tests', 'test_stack_spec.py'))
    suite.addTests(loader.loadTestsFromModule(t15))

    t16 = load_module('test_spacers', os.path.join(REPO_ROOT, 'tests', 'test_spacers.py'))
    suite.addTests(loader.loadTestsFromModule(t16))

    t17 = load_module('test_stack_consistency', os.path.join(REPO_ROOT, 'tests', 'test_stack_consistency.py'))
    suite.addTests(loader.loadTestsFromModule(t17))

    t18 = load_module('test_pump_pcb', os.path.join(REPO_ROOT, 'tests', 'test_pump_pcb.py'))
    suite.addTests(loader.loadTestsFromModule(t18))

    t19 = load_module('test_kicad_drc_erc', os.path.join(REPO_ROOT, 'tests', 'test_kicad_drc_erc.py'))
    suite.addTests(loader.loadTestsFromModule(t19))

    t20 = load_module('test_signal_viewer_bundle', os.path.join(REPO_ROOT, 'tests', 'test_signal_viewer_bundle.py'))
    suite.addTests(loader.loadTestsFromModule(t20))

    t21 = load_module('test_circuit_simulation', os.path.join(REPO_ROOT, 'tests', 'test_circuit_simulation.py'))
    suite.addTests(loader.loadTestsFromModule(t21))

    t22 = load_module('test_docs_and_references', os.path.join(REPO_ROOT, 'tests', 'test_docs_and_references.py'))
    suite.addTests(loader.loadTestsFromModule(t22))

    t23 = load_module('test_ffc_orientation', os.path.join(REPO_ROOT, 'tests', 'test_ffc_orientation.py'))
    suite.addTests(loader.loadTestsFromModule(t23))

    t24 = load_module('test_version_sync', os.path.join(REPO_ROOT, 'tests', 'test_version_sync.py'))
    suite.addTests(loader.loadTestsFromModule(t24))

    if "--e2e" in sys.argv:
        t_e2e = load_module('test_signal_viewer_e2e', os.path.join(REPO_ROOT, 'tests', 'e2e', 'test_signal_viewer_e2e.py'))
        suite.addTests(loader.loadTestsFromModule(t_e2e))

    print(f"Loaded {suite.countTestCases()} unit, formal proof, and E2E tests from tests/.")
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
