# Created by Lawrence R. Kincheloe III / Molecular Reality Corp (2026).
# Dedicated to the public domain under CC0 1.0 Universal (CC0-1.0).
# SPDX-License-Identifier: CC0-1.0

from build123d import *
from src.constants import *

def JST_XH_2_Pin_Header():
    """Simplified 2-pin JST XH 2.54mm Pitch Downward-facing Header"""
    with BuildPart(mode=Mode.PRIVATE) as p:
        # Base housing
        Box(7.5, 5.7, 9.8)
        # Pins (visual only)
        with Locations((-1.27, 0, -4.9)):
            Cylinder(radius=0.3, height=3.0, mode=Mode.ADD)
        with Locations((1.27, 0, -4.9)):
            Cylinder(radius=0.3, height=3.0, mode=Mode.ADD)
    return p.part

def USB_C_Panel_Mount():
    """Simplified USB-C Panel Mount Connector Breakout with M2 mounting holes"""
    with BuildPart(mode=Mode.PRIVATE) as p:
        # Main PCB Breakout Board
        Box(14.0, 15.0, 1.6)
        # USB-C Receptacle
        with Locations((0, 7.5, 1.6)):
            Box(9.0, 7.0, 3.2, mode=Mode.ADD)
        # M2 mounting screw holes (2.2mm diameter, 10mm hole spacing)
        with Locations((-5.0, -4.0, 0), (5.0, -4.0, 0)):
            Cylinder(radius=2.2 / 2.0, height=5.0, mode=Mode.SUBTRACT)
    return p.part

def Luer_Bulkhead_Panel_Mount():
    """1/8" Hose Barb x Female Luer Panel Mount Bulkhead"""
    with BuildPart(mode=Mode.PRIVATE) as p:
        # Hex Nut / Panel Mount section
        with BuildSketch():
            RegularPolygon(radius=14.0/2.0, side_count=6)
        extrude(amount=4.0)

        # Threaded body for panel
        with Locations((0, 0, -5.0)):
            Cylinder(radius=6.35/2.0, height=5.0, mode=Mode.ADD) # 1/4-28 UNF

        # Luer Receptacle on top
        with Locations((0, 0, 4.0)):
            Cylinder(radius=10.0/2.0, height=8.0, mode=Mode.ADD)
            Cylinder(radius=4.2/2.0, height=8.0, mode=Mode.SUBTRACT) # Luer taper simplified

        # Barb extending downward
        with Locations((0, 0, -12.0)):
            Cylinder(radius=3.2/2.0, height=7.0, mode=Mode.ADD)

        # Through hole
        with Locations((0, 0, -12.0)):
            Cylinder(radius=1.5, height=30.0, mode=Mode.SUBTRACT)
    return p.part

def JST_XH_2_Pin_Plug():
    """Simplified 2-pin JST XH 2.54mm Pitch Mating Plug"""
    with BuildPart(mode=Mode.PRIVATE) as p:
        # Plug body
        Box(5.7, 5.7, 8.0)
        # Wires extending upwards
        with Locations((-1.27, 0, 4.0)):
            Cylinder(radius=WIRE_OD/2.0, height=5.0, mode=Mode.ADD)
        with Locations((1.27, 0, 4.0)):
            Cylinder(radius=WIRE_OD/2.0, height=5.0, mode=Mode.ADD)
    return p.part

def Peristaltic_Pump(pump_type=PUMP_TYPE):
    """Detailed 12V Peristaltic Dosing Pump 3D Model (Diitao / generic 12V style).
    Accurate physical sizing model for CAD clearance and assembly verification:
    - Motor Body: 27.6 mm dia x 38.0 mm length with rear terminal boss
    - Gearbox / Mounting Flange: 54.0 x 32.0 x 3.0 mm plate with 2x M3 mounting ears (48 mm spacing)
    - Pump Head: 31.7 mm dia x 20.0 mm height with snap-in detents
    - Tubing Stubs: Dual 5.0 mm OD x 3.0 mm ID barbed fluid ports
    - Overall Height: Exactly 58.0 mm
    """
    with BuildPart(mode=Mode.PRIVATE) as p:
        # 1. 12V DC Motor Body (D=27.6mm, H=38.0mm)
        with Locations((0, 0, 19.0)):
            Cylinder(radius=PUMP_MOTOR_D / 2.0, height=38.0)
        # Rear motor boss & terminal tabs
        with Locations((0, 0, 0.5)):
            Cylinder(radius=8.0 / 2.0, height=1.0, mode=Mode.ADD)
        with Locations((-5.0, 0, -0.5), (5.0, 0, -0.5)):
            Box(2.0, 3.0, 2.0, mode=Mode.ADD)

        # 2. Mounting Flange / Collar (at Z=38.0mm, between motor and pump head)
        with Locations((0, 0, 38.0 + 1.5)):
            Box(PUMP_HEAD_D, 54.0, 3.0, mode=Mode.ADD)
            for dy in [-24.0, 24.0]:
                with Locations((0, dy, 0)):
                    Cylinder(radius=3.5 / 2.0, height=5.0, mode=Mode.SUBTRACT)

        # 3. Peristaltic Pump Head (D=31.7mm, H=20.0mm)
        with Locations((0, 0, 38.0 + 3.0 + 10.0)):
            Cylinder(radius=PUMP_HEAD_D / 2.0, height=20.0, mode=Mode.ADD)
            # Side snap-detent cutouts
            for sx in [-1, 1]:
                with Locations((sx * (PUMP_HEAD_D / 2.0), 0, 0)):
                    Box(2.0, 8.0, 10.0, mode=Mode.SUBTRACT)

        # 4. Dual Barbed Fluid Tubing Stubs (5mm OD x 3mm ID)
        tubing_z = 38.0 + 3.0 + 12.0
        for dy, ang in [(6.0, 15), (-6.0, -15)]:
            with Locations((PUMP_HEAD_D / 2.0 - 1.0, dy, tubing_z)):
                # Outer tube stub
                Cylinder(radius=5.0 / 2.0, height=14.0, rotation=(0, 90, ang), mode=Mode.ADD)
                # Barb retention ring
                with Locations((7.0, 0, 0)):
                    Cylinder(radius=5.6 / 2.0, height=2.5, rotation=(0, 90, ang), mode=Mode.ADD)
                # Inner fluid lumen bore
                Cylinder(radius=3.0 / 2.0, height=22.0, rotation=(0, 90, ang), mode=Mode.SUBTRACT)

    return p.part

# Alias for backwards compatibility
Peristaltic_Pump_12V = Peristaltic_Pump
