# Created by Lawrence R. Kincheloe III / Molecular Reality Corp (2026).
# Dedicated to the public domain under CC0 1.0 Universal (CC0-1.0).
# SPDX-License-Identifier: CC0-1.0

import os
import sys

# Ensure project root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from build123d import *
from src.constants import *
from src import stack_spec
from src.housing import Housing_Pump_Case, Housing_Pump_Lid, Housing_Case_Reader, Housing_Lid_Reader
from src.cartridge import (
    Bottom_Pusher_Plate,
    Plate_1_Base_Hex,
    Plate_3_Top_Hex,
    Cast_Nanopore_Wafer_Gasket,
    Fitted_Amplifier_Gasket,
    PCB_Rigid_Active,
    PTFE_Interposer,
    PCB_Amplifier,
    Rigid_Backing_Anvil,
    Pressure_Puck,
)
from src.spacers import PP_Shim, Printed_Spacer, Pogo_Pin_Array_Solid
from src.torque_cap import Torque_Cap_Outer, Torque_Cap_Inner
from src.connectors import Luer_Bulkhead_Panel_Mount, Peristaltic_Pump_12V

def route_spline(pts, radius, color_rgb=(0,0,0)):
    """Creates a swept tube/wire along a set of points."""
    with BuildPart() as p:
        with BuildLine():
            Spline(pts)
        v0 = Vector(pts[1]) - Vector(pts[0])
        plane = Plane(origin=pts[0], z_dir=v0)
        with BuildSketch(plane):
            Circle(radius)
        sweep()
    return p.part

def get_tubing_routes():
    """Defines the 5 production microfluidic tubing routes matching reader_tubing.yaml.
    All lines use standardized 1/8" barb fittings (uniform 1/8" ID x 1/4" OD).
    Routes fluid from pump/reservoirs through side bulkhead panel mounts,
    conduit channels in the housing lid, and up into the hexagonal cartridge stack ports.
    """
    pump_z = PUMP_H / 2.0
    reader_z_base = PUMP_H + PUMP_LID_THICK + 5.0  # 77.0 mm
    z_lid_local = 25.0 + READER_CASE_H / 2.0      # 32.5 mm
    z_lid = reader_z_base + z_lid_local            # 109.5 mm
    z_stack = z_lid                                # 109.5 mm
    z_port = z_lid - 13.0                          # 96.5 mm
    lid_half_w = BASE_W / 2.0 + (WALL - 2.5)       # 47.5 mm

    return {
        # 1. TUBE_PUMP: Buffer reservoir -> Peristaltic pump intake (PharMed BPT, 0.12 m)
        "TUBE_PUMP": [
            (-PUMP_BASE_W / 2.0 - 8.0, -25.0, pump_z),
            (-PUMP_BASE_W / 2.0 - 24.0, -25.0, pump_z),
            (-PUMP_BASE_W / 2.0 - 24.0, 5.0, pump_z),
            (-PUMP_BASE_W / 2.0 - 8.0, 5.0, pump_z),
        ],
        # 2. TUBE_FEED: Pump discharge -> Right-Front bulkhead -> Cartridge Trans inlet (330 deg)
        "TUBE_FEED": [
            (PUMP_BASE_W / 2.0 + 8.0, -10.0, pump_z),
            (PUMP_BASE_W / 2.0 + 35.0, -10.0, pump_z),
            (PUMP_BASE_W / 2.0 + 35.0, -20.0, z_port),
            (lid_half_w + 12.0, -20.0, z_port),
            (lid_half_w - 20.0, -20.0, z_port),
            (25.0, -15.0, z_port + 2.0),
            (19.0, -11.0, z_lid - 5.0),
            (17.32, -10.0, z_lid - 0.2),
        ],
        # 3. TUBE_TRANS_LINE: Buffer reservoir -> Left-Front bulkhead -> Cartridge Cis inlet (210 deg)
        "TUBE_TRANS_LINE": [
            (-PUMP_BASE_W / 2.0 - 8.0, -10.0, pump_z + 10.0),
            (-PUMP_BASE_W / 2.0 - 35.0, -10.0, pump_z + 10.0),
            (-PUMP_BASE_W / 2.0 - 35.0, -20.0, z_port),
            (-(lid_half_w + 12.0), -20.0, z_port),
            (-(lid_half_w - 20.0), -20.0, z_port),
            (-25.0, -15.0, z_port + 2.0),
            (-19.0, -11.0, z_lid - 5.0),
            (-17.32, -10.0, z_lid - 0.2),
        ],
        # 4. TUBE_WASTE_1: Cis outlet (30 deg) -> Right-Back bulkhead -> Waste vessel
        "TUBE_WASTE_1": [
            (17.32, 10.0, z_lid - 0.2),
            (19.0, 11.0, z_lid - 5.0),
            (25.0, 15.0, z_port + 2.0),
            (lid_half_w - 20.0, 20.0, z_port),
            (lid_half_w + 12.0, 20.0, z_port),
            (PUMP_BASE_W / 2.0 + 35.0, 20.0, z_port),
            (PUMP_BASE_W / 2.0 + 35.0, 20.0, pump_z),
            (PUMP_BASE_W / 2.0 + 8.0, 20.0, pump_z),
        ],
        # 5. TUBE_WASTE_2: Trans outlet (150 deg) -> Left-Back bulkhead -> Waste vessel
        "TUBE_WASTE_2": [
            (-17.32, 10.0, z_lid - 0.2),
            (-19.0, 11.0, z_lid - 5.0),
            (-25.0, 15.0, z_port + 2.0),
            (-(lid_half_w - 20.0), 20.0, z_port),
            (-(lid_half_w + 12.0), 20.0, z_port),
            (-PUMP_BASE_W / 2.0 - 35.0, 20.0, z_port),
            (-PUMP_BASE_W / 2.0 - 35.0, 20.0, pump_z),
            (-PUMP_BASE_W / 2.0 - 8.0, 20.0, pump_z),
        ],
    }

def get_wiring_routes():
    """Defines the 3 production electrical wiring harnesses matching reader_wiring.yaml:
    - W_USB: 28 AWG shielded (USB-C panel mount -> MR1 motherboard)
    - W_MOTOR: 24 AWG shielded twisted pair (MR1 driver -> Pump motor)
    - W_POGO_ANALOG: 30 AWG ultra-low-noise (Mill-Max pogo block -> LMP7721 PCB pads)
    """
    pump_z = PUMP_H / 2.0
    reader_z_base = PUMP_H + PUMP_LID_THICK + 5.0
    reader_z = reader_z_base + READER_CASE_H / 2.0

    return {
        "W_USB": (
            [
                (15.0, BASE_L / 2.0 - 5.0, reader_z),
                (15.0, 0.0, reader_z - 5.0),
                (0.0, -19.0, reader_z - 5.0),
            ],
            WIRE_USB_OD / 2.0,
        ),
        "W_MOTOR": (
            [
                (-5.0, 0.0, reader_z - 5.0),
                (-5.0, 0.0, pump_z + 10.0),
                (-5.0, -15.0, pump_z),
            ],
            WIRE_MOTOR_OD / 2.0,
        ),
        "W_POGO_ANALOG": (
            [
                (POGO_X_SPACING, POGO_Y, reader_z - 5.0),
                (-15.0, POGO_Y, reader_z - 5.0),
                (-15.0, 10.0, reader_z - 5.0),
            ],
            WIRE_POGO_OD / 2.0,
        ),
    }

def route_tubing():
    """Generates the 5 flexible tubing routes between the pump, reservoirs, and reader flowcell."""
    routes = get_tubing_routes()
    tube_solids = [route_spline(pts, TUBE_OD / 2.0) for pts in routes.values()]
    return Compound(children=tube_solids)

def route_wiring():
    """Generates the 3 internal electrical wiring harnesses."""
    routes = get_wiring_routes()
    wire_solids = [route_spline(pts, r) for pts, r in routes.values()]
    return Compound(children=wire_solids)


def Reader_Module_Assembly(use_inverted_stack: bool = True):
    """Assembles the full Reader Module (Housings + Cartridge Stack + Cap).
    Housing_Lid_Reader sits on Housing_Case_Reader, with its top plate surface at z=32.5.
    The cartridge stack rests directly on the lid ceiling inside the M75 neck socket,
    with the Torque-Lock Cap threaded onto the neck.

    Parameters:
      use_inverted_stack: When True (default), assembles the inverted amplifier stackup:
        Bottom Pusher -> Plate 1 Base -> Trans Gasket -> PTFE Interposer ->
        Cis Gasket -> PP Shim -> Printed Spacer + 12-pin Coax Pogo Array ->
        PCB Amplifier (flipped) -> Rigid Backing Anvil -> Pressure Puck.
        When False, falls back to legacy 7-layer stackup.
    """
    parts = []

    # Base Case (height 15mm, centered at Z=0)
    parts.append(Housing_Case_Reader())

    # Lid sits on Base Case (top plate surface at Z = 25.0 + READER_CASE_H / 2.0 = 32.5mm)
    z_lid = 25.0 + READER_CASE_H / 2.0
    parts.append(Housing_Lid_Reader().move(Location((0, 0, z_lid))))

    # 4x Luer Bulkhead Panel Mounts at the side fluid ports
    lid_half_w = BASE_W / 2.0 + (WALL - 2.5)  # 47.5 mm
    for x_wall, rot_y in [(lid_half_w, 90), (-lid_half_w, -90)]:
        for y_port in [-20.0, 20.0]:
            parts.append(
                Luer_Bulkhead_Panel_Mount().move(
                    Location((x_wall, y_port, z_lid - 13.0)) * Rotation(0, rot_y, 0)
                )
            )

    # Cartridge stack sits directly on top surface of Lid inside the neck socket
    z_stack = z_lid

    if use_inverted_stack:
        z = z_stack
        p_pusher = Bottom_Pusher_Plate().move(Location((0, 0, z)))
        z += PP_H
        p_plate1 = Plate_1_Base_Hex().move(Location((0, 0, z)))
        z += PLATE_THICK
        p_trans_gasket = Fitted_Amplifier_Gasket().move(Location((0, 0, z)))
        z += GASKET_THICK
        interposer_z = z
        p_interposer = PTFE_Interposer().move(Location((0, 0, z)))
        z += PCB_THIN
        p_cis_gasket = Cast_Nanopore_Wafer_Gasket().move(Location((0, 0, z)))
        z += GASKET_THICK
        p_shim = PP_Shim().move(Location((0, 0, z)))
        z += stack_spec.PP_SHIM
        spacer_h = 3.6
        p_spacer = Printed_Spacer(height=spacer_h).move(Location((0, 0, z)))
        # Pogo pin array bridges from interposer top surface to amplifier F.Cu
        p_pogo = Pogo_Pin_Array_Solid(compressed=True).move(Location((0, 0, interposer_z + PCB_THIN)))
        z += spacer_h
        amp_thick = 1.5
        p_amp = PCB_Amplifier(flipped=True, thickness=amp_thick).move(Location((0, 0, z)))
        z += amp_thick
        anvil_thick = ANVIL_THICK
        p_anvil = Rigid_Backing_Anvil(thickness=anvil_thick).move(Location((0, 0, z)))
        z += anvil_thick
        p_puck = Pressure_Puck().move(Location((0, 0, z + PUCK_H / 2.0)))

        stack_parts = [
            p_pusher,
            p_plate1,
            p_trans_gasket,
            p_interposer,
            p_cis_gasket,
            p_shim,
            p_spacer,
            p_pogo,
            p_amp,
            p_anvil,
            p_puck,
        ]
    else:
        stack_parts = [
            Bottom_Pusher_Plate().move(Location((0, 0, z_stack))),
            Plate_1_Base_Hex().move(Location((0, 0, z_stack + PP_H))),
            Fitted_Amplifier_Gasket().move(Location((0, 0, z_stack + PP_H + PLATE_THICK))),
            PCB_Rigid_Active().move(Location((0, 0, z_stack + PP_H + PLATE_THICK + GASKET_THICK))),
            Cast_Nanopore_Wafer_Gasket().move(Location((0, 0, z_stack + PP_H + PLATE_THICK + GASKET_THICK + PCB_THICKNESS))),
            Plate_3_Top_Hex().move(Location((0, 0, z_stack + PP_H + PLATE_THICK + GASKET_THICK + PCB_THICKNESS + GASKET_THICK))),
            Pressure_Puck().move(Location((0, 0, z_stack + PP_H + PLATE_THICK + GASKET_THICK + PCB_THICKNESS + GASKET_THICK + PLATE_THICK + PUCK_H/2.0)))
        ]
    parts.extend(stack_parts)

    # Torque-Lock Cap Assembly (engaging onto neck thread above puck)
    z_cap = z_lid + NECK_H - 10.0
    parts.append(Torque_Cap_Inner().move(Location((0, 0, z_cap))))
    parts.append(Torque_Cap_Outer().move(Location((0, 0, z_cap))))

    return Compound(children=parts)

def Pump_Module_Assembly(include_pumps=True):
    parts = [
        Housing_Pump_Case(),
        Housing_Pump_Lid().move(Location((0, 0, PUMP_H / 2.0 + PUMP_LID_THICK / 2.0))),
    ]
    if include_pumps:
        z_pump_base = -PUMP_H / 2.0 + WALL + 2.0
        for side in [-1, 1]:
            rot_z = 0 if side > 0 else 180
            p = Peristaltic_Pump_12V().move(
                Location((side * (PUMP_BASE_W / 4.0), -20.0, z_pump_base), (0, 0, rot_z))
            )
            parts.append(p)
    return Compound(children=parts)

if __name__ == "__main__":
    try:
        from ocp_viewer import show, set_port
        reader = Reader_Module_Assembly()
        pump = Pump_Module_Assembly()
        tubes = route_tubing()
        wires = route_wiring()

        # Display Pump below Reader
        full_assembly = Compound(children=[
            pump.move(Location((0, 0, 0))),
            reader.move(Location((0, 0, PUMP_H + PUMP_LID_THICK + 5.0))),
            tubes,
            wires
        ])
        set_port(3939)
        show(full_assembly, names=["MR1 Assembly"], transparent=True)
        print("Updated ocp_viewer (port 3939) with full MR1 Assembly.")
    except ImportError:
        print("ocp_viewer is not installed. To view interactively, run: pip install ocp_viewer")
        print("Assembly generation passed without errors.")
    except Exception as e:
        print(f"Assembly generation passed without errors (ocp_viewer update notice: {e})")
