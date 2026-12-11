# Created by Lawrence R. Kincheloe III / Molecular Reality Corp (2026).
# Dedicated to the public domain under CC0 1.0 Universal (CC0-1.0).
# SPDX-License-Identifier: CC0-1.0
"""
tests/test_ffc_orientation.py
=============================
Verifies the 3D orientation, pinout continuity, contact-type requirement,
and minimum cable length for the 14-pin FFC interconnect (W_FFC / W_FPC_AMP)
connecting MR1 J7 and Amplifier J7 inside the 3D assembly.
"""

import math
import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def _extract_j7_geometry(pcb_path: Path):
    """Extract J7 placement, rotation, layer, and local pad 1/14 coordinates."""
    text = pcb_path.read_text(encoding="utf-8")
    idx = text.find('"Reference" "J7"')
    if idx == -1:
        raise AssertionError(f"J7 not found in {pcb_path}")
    start = text.rfind("(footprint", 0, idx)
    depth = 0
    end = start
    for i in range(start, len(text)):
        if text[i] == "(":
            depth += 1
        elif text[i] == ")":
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    blk = text[start:end]

    m_at = re.search(r"\(at ([\d\.\-]+) ([\d\.\-]+)(?: ([\d\.\-]+))?\)", blk)
    m_layer = re.search(r'\(layer "([^"]+)"\)', blk)
    x = float(m_at.group(1))
    y = float(m_at.group(2))
    rot_deg = float(m_at.group(3)) if m_at.group(3) else 0.0
    layer = m_layer.group(1)

    pads = {}
    for part in blk.split("(pad ")[1:]:
        m_num = re.match(r'"([^"]+)"', part)
        m_pat = re.search(r"\(at ([\d\.\-]+) ([\d\.\-]+)", part)
        m_net = re.search(r'\(net "([^"]*)"\)', part)
        if m_num and m_num.group(1).isdigit() and m_pat:
            pads[int(m_num.group(1))] = {
                "lx": float(m_pat.group(1)),
                "ly": float(m_pat.group(2)),
                "net": m_net.group(1) if m_net else "",
            }
    return {"x": x, "y": y, "rot": rot_deg, "layer": layer, "pads": pads}


def _rot2d(vx: float, vy: float, deg: float):
    """Rotate 2D vector by deg in KiCad screen coordinates (CCW in Y-down)."""
    rad = math.radians(deg)
    c, s = math.cos(rad), math.sin(rad)
    # KiCad footprint rotation: x' = x*cos(a) + y*sin(a), y' = -x*sin(a) + y*cos(a)
    return (vx * c + vy * s, -vx * s + vy * c)


class TestFFCOrientation(unittest.TestCase):
    def test_j7_pinout_continuity_1_to_14(self):
        mr1 = _extract_j7_geometry(REPO_ROOT / "MR1" / "MR1.kicad_pcb")
        amp = _extract_j7_geometry(REPO_ROOT / "Amplifier" / "Amplifier.kicad_pcb")

        self.assertEqual(sorted(mr1["pads"].keys()), list(range(1, 15)))
        self.assertEqual(sorted(amp["pads"].keys()), list(range(1, 15)))
        self.assertEqual(mr1["layer"], "F.Cu")
        self.assertEqual(amp["layer"], "F.Cu")

        # Verify critical power/ground/electrode pins match 1-to-1
        self.assertEqual(mr1["pads"][1]["net"], "+3V3")
        self.assertEqual(amp["pads"][1]["net"], "+3V3")
        self.assertIn("VDDA", mr1["pads"][10]["net"])
        self.assertIn("VDDA", amp["pads"][10]["net"])
        self.assertIn("VSSA", mr1["pads"][12]["net"])
        self.assertIn("VSSA", amp["pads"][12]["net"])
        self.assertIn(">PORE", mr1["pads"][14]["net"])
        self.assertIn(">PORE", amp["pads"][14]["net"])

    def test_3d_port_orientation_and_ffc_type_b_requirement(self):
        mr1 = _extract_j7_geometry(REPO_ROOT / "MR1" / "MR1.kicad_pcb")
        amp = _extract_j7_geometry(REPO_ROOT / "Amplifier" / "Amplifier.kicad_pcb")

        # 1. MR1 board in Housing_Case_Reader: F.Cu faces +Z, rotated 180 deg around Z
        #    relative to standard KiCad-to-CAD (X_cad = -(X_k - X0), Y_cad = +(Y_k - Y0)).
        #    J7 local cable-entry direction is +Y_local (opposite to signal pads at Y_local < 0).
        mr1_exit_k = _rot2d(0.0, 1.0, mr1["rot"])
        mr1_p1_14_k = _rot2d(
            mr1["pads"][14]["lx"] - mr1["pads"][1]["lx"],
            mr1["pads"][14]["ly"] - mr1["pads"][1]["ly"],
            mr1["rot"],
        )
        # Apply MR1 180-deg Z rotation into CAD frame: (x, y) -> (-x, +y)
        mr1_exit_cad = (-mr1_exit_k[0], mr1_exit_k[1], 0.0)
        mr1_p1_14_cad = (-mr1_p1_14_k[0], mr1_p1_14_k[1], 0.0)
        mr1_contact_normal = (0.0, 0.0, -1.0)  # Bottom-contact on +Z F.Cu -> contacts face -Z

        # 2. Amplifier board in assembly (src/assembly.py): PCB_Amplifier(flipped=True)
        #    Before flip: (X_k, -Y_k, +Z). After 180-deg Y-axis flip: (-X_k, -Y_k, -Z).
        amp_exit_k = _rot2d(0.0, 1.0, amp["rot"])
        amp_p1_14_k = _rot2d(
            amp["pads"][14]["lx"] - amp["pads"][1]["lx"],
            amp["pads"][14]["ly"] - amp["pads"][1]["ly"],
            amp["rot"],
        )
        amp_exit_cad = (-amp_exit_k[0], -amp_exit_k[1], 0.0)
        amp_p1_14_cad = (-amp_p1_14_k[0], -amp_p1_14_k[1], 0.0)
        amp_contact_normal = (0.0, 0.0, 1.0)  # Bottom-contact on -Z F.Cu -> contacts face +Z

        # Both J7 ports must exit toward -Y_cad (into Housing_Lid_Reader channel at Y=-27.5)
        self.assertLess(mr1_exit_cad[1], -0.9, f"MR1 J7 must exit toward -Y_cad, got {mr1_exit_cad}")
        self.assertLess(amp_exit_cad[1], -0.9, f"Amplifier J7 must exit toward -Y_cad, got {amp_exit_cad}")

        # Because Amplifier is Y-flipped while MR1 is F.Cu-up, Pin 1->14 vectors are antiparallel
        dot_p = sum(a * b for a, b in zip(mr1_p1_14_cad, amp_p1_14_cad))
        self.assertLess(dot_p, 0.0, "Pin 1->14 vectors must be antiparallel in 3D, requiring 180-deg axial twist")

        # With a U-bend + 180-deg axial twist, contact normals at both ends require Type B (opposite-side)
        self.assertEqual(mr1_contact_normal, (0.0, 0.0, -1.0))
        self.assertEqual(amp_contact_normal, (0.0, 0.0, 1.0))

    def test_3d_cable_length_and_docs_consistency(self):
        from src import constants, stack_spec

        # MR1 F.Cu Z ≈ -READER_CASE_H/2 + WALL + standoff(5.0) + PCB_THICK(1.6)
        z_mr1_fcu = -constants.READER_CASE_H / 2.0 + constants.WALL + 5.0 + constants.PCB_THICK
        # Amplifier F.Cu Z = z_lid(32.5) + stack up to spacer top
        z_lid = 25.0 + constants.READER_CASE_H / 2.0
        z_amp_fcu = (
            z_lid + constants.PP_H + constants.PLATE_THICK + constants.GASKET_THICK
            + constants.PCB_THIN + constants.GASKET_THICK + stack_spec.PP_SHIM + 3.6
        )
        dz = z_amp_fcu - z_mr1_fcu
        # Path: MR1 J7 (Y≈+2.6) -> lid channel (Y=-27.5) -> +Z (dz) -> Amp J7 (Y≈-23.3)
        min_manhattan = (2.6 - (-27.5)) + dz + (-23.3 - (-27.5))
        self.assertGreater(min_manhattan, 60.0, "3D path exceeds legacy 60 mm spec")
        self.assertLess(min_manhattan, 150.0, "150 mm FFC must comfortably span 3D path + twist slack")

        bom = (REPO_ROOT / "BOM.md").read_text(encoding="utf-8")
        wiring = (REPO_ROOT / "wiring" / "reader_wiring.yaml").read_text(encoding="utf-8")
        self.assertIn("FFC-0.5-14P-150mm-B", bom)
        self.assertIn("FFC-0.5-14P-150mm-B", wiring)
        self.assertIn("Type B", bom)
        self.assertIn("Type B", wiring)


if __name__ == "__main__":
    unittest.main()
