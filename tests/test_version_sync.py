# Created by Lawrence R. Kincheloe III / Molecular Reality Corp (2026).
# Dedicated to the public domain under CC0 1.0 Universal (CC0-1.0).
# SPDX-License-Identifier: CC0-1.0

"""
Verify that hardware_versions.json, KiCad title blocks / project variables /
${REVISION} silkscreen markings, firmware configs & pinout.h, and documentation
are all mutually synchronized with KiCad as the source of truth.
"""

import unittest
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.export_manager import verify_version_sync


class TestVersionAndPinoutSync(unittest.TestCase):
    def test_hardware_firmware_doc_sync(self):
        self.assertTrue(
            verify_version_sync(verbose=False),
            "KiCad PCBs, schematics, firmware headers/pinout, or docs are out of sync with hardware_versions.json",
        )


if __name__ == "__main__":
    unittest.main()
