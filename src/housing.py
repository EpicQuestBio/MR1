# Created by Lawrence R. Kincheloe III / Molecular Reality Corp (2026).
# Dedicated to the public domain under CC0 1.0 Universal (CC0-1.0).
# SPDX-License-Identifier: CC0-1.0

from build123d import *
from src.constants import *
from src.common import Weep_Duct_Holes, generate_helical_thread
import math

def Housing_Pump_Case(pump_type=PUMP_TYPE):
    """Bottom Pump Module Base Case - Single Manifold Solid."""
    with BuildPart(mode=Mode.PRIVATE) as p:
        # 1. Main Block (cuboid with Z edges rounded)
        Box(PUMP_BASE_W + 2 * WALL, PUMP_BASE_L + 2 * WALL, PUMP_H)
        edges_to_fillet = p.edges().filter_by(Axis.Z)
        if edges_to_fillet:
            fillet(edges_to_fillet, radius=WALL)

        # 2. Internal Bucket
        bucket_h = PUMP_H - WALL + 0.1
        with Locations((0, 0, WALL / 2.0 + 0.05)):
            with BuildPart(mode=Mode.PRIVATE) as bucket:
                Box(PUMP_BASE_W - 2 * WALL, PUMP_BASE_L - 2 * WALL, bucket_h)
                edges = bucket.edges().filter_by(Axis.Z)
                if edges:
                    fillet(edges, radius=2.0)
            insert(bucket.part, mode=Mode.SUBTRACT)

        # 3. Fluid Ports with Bosses on Side Walls (Left and Right at Y = +/- 20)
        boss_d = 20.0
        boss_len = WALL * 3.0  # 15.0 mm matching OpenSCAD cyl(h=wall*3, d=20, anchor=CENTER)
        port_d = 6.35
        for x_side in [-(PUMP_BASE_W / 2.0 + WALL), (PUMP_BASE_W / 2.0 + WALL)]:
            rot = (0, -90, 0) if x_side < 0 else (0, 90, 0)
            for y_pos in [-20.0, 20.0]:
                with Locations((x_side, y_pos, 0)):
                    Cylinder(radius=boss_d / 2.0, height=boss_len, rotation=rot, mode=Mode.ADD)
                    Cylinder(radius=port_d / 2.0, height=WALL * 4.0, rotation=rot, mode=Mode.SUBTRACT)

        # 4. Ergonomic, Smooth D-Handle on Front Wall
        # Attaches solidly to front wall at Y = -(PUMP_BASE_L / 2.0 + WALL) = -60 mm
        handle_tube_d = 12.0
        y_wall = -(PUMP_BASE_L / 2.0 + WALL)
        y_outer = y_wall - 32.0
        z_span = 20.0
        with BuildLine() as handle_path:
            Line((0, y_wall + 2.0, z_span), (0, y_outer, z_span))
            Line((0, y_outer, z_span), (0, y_outer, -z_span))
            Line((0, y_outer, -z_span), (0, y_wall + 2.0, -z_span))
            corners = [v for v in handle_path.vertices() if abs(v.Y - y_outer) < 0.01]
            fillet(corners, radius=12.0)

        pl = Plane(origin=(0, y_wall + 2.0, z_span), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
        with BuildPart(mode=Mode.PRIVATE) as hp:
            with BuildSketch(pl):
                Circle(radius=handle_tube_d / 2.0)
            sweep(path=handle_path.line)
        insert(hp.part, mode=Mode.ADD)

        # 5. Top Knife-Edge Seal Ridge (matching Lid O-ring groove)
        with BuildPart(mode=Mode.PRIVATE) as seal:
            with BuildSketch() as s_seal:
                RectangleRounded(PUMP_BASE_W - 8.0 + 0.6, PUMP_BASE_L - 8.0 + 0.6, 3.3)
                RectangleRounded(PUMP_BASE_W - 8.0 - 0.6, PUMP_BASE_L - 8.0 - 0.6, 2.7, mode=Mode.SUBTRACT)
            extrude(s_seal.sketch, amount=0.6)
        insert(seal.part.move(Location((0, 0, PUMP_H / 2.0))), mode=Mode.ADD)

        # 6. Dual Peristaltic Pump Mounting Bosses & Screw Holes on Floor
        # Moved forward to py = -20.0 mm (away from back wall USB slots at Y = +60.0 mm)
        z_floor = -PUMP_H / 2.0 + WALL
        if pump_type != "Blank":
            mount_d = PUMP_MOUNT_D if pump_type == "Diitao" else (PUMP_MOUNT_D if pump_type == "Custom" else 0.0)
            for side in [-1, 1]:
                px = side * (PUMP_BASE_W / 4.0)
                py = -20.0
                # Central motor pocket / clearance
                if mount_d > 0:
                    with Locations((px, py, z_floor)):
                        Cylinder(radius=mount_d / 2.0, height=WALL * 2, mode=Mode.SUBTRACT)
                # 2x M3 mounting bosses along Y (spaced 48mm matching peristaltic pump flange)
                for dy in [-24.0, 24.0]:
                    with Locations((px, py + dy, z_floor + 2.0)):
                        Cylinder(radius=4.0, height=4.0, mode=Mode.ADD)
                        Cylinder(radius=3.2 / 2.0, height=10.0, mode=Mode.SUBTRACT)

        # 7. PCB Mounting Standoffs matching Pump.kicad_pcb mechanical mounting holes (MH1-MH4)
        # Board dimensions: 88 x 51.8 mm, spanning Y = -1.8 mm to Y = +50.0 mm (rear edge at back wall)
        # MH1, MH2: at (+/-38.0, +44.0 mm) - rear holes
        # MH3, MH4: at (+/-38.0, +6.0 mm) - front holes
        pcb_standoff_h = 6.0
        pcb_standoff_r = 7.0 / 2.0
        for mx in [-38.0, 38.0]:
            for my in [6.0, 44.0]:
                with Locations((mx, my, z_floor + pcb_standoff_h / 2.0)):
                    Cylinder(radius=pcb_standoff_r, height=pcb_standoff_h, mode=Mode.ADD)
                    Cylinder(radius=4.2 / 2.0, height=pcb_standoff_h + 2.0, mode=Mode.SUBTRACT)

        # 8. Back Wall Connectivity (USB-C cutouts aligned with PCB on standoffs)
        usb_z = z_floor + pcb_standoff_h + 1.6 / 2.0 + 1.5
        with Locations((0, PUMP_BASE_L / 2.0 + WALL, usb_z)):
            with Locations((-15, 0, 0), (15, 0, 0)):
                Box(13, WALL * 4, 7, mode=Mode.SUBTRACT)

        # 9. Lid Mounts (Corner M3 Heat-Set Insert Holes)
        for x_sign in [-1, 1]:
            for y_sign in [-1, 1]:
                with Locations((x_sign * PUMP_BASE_W / 2.0, y_sign * PUMP_BASE_L / 2.0, PUMP_H / 2.0 - 4.0)):
                    Cylinder(radius=4.2 / 2.0, height=10.0, mode=Mode.SUBTRACT)

    return p.part

def Housing_Pump_Lid():
    """Lid for the pump case - Single Manifold Solid."""
    lid_thick = PUMP_LID_THICK
    local_seal_lip_h = 5.0
    with BuildPart(mode=Mode.PRIVATE) as p:
        Box(PUMP_BASE_W + 2 * WALL, PUMP_BASE_L + 2 * WALL, lid_thick)
        edges = p.edges().filter_by(Axis.Z)
        if edges:
            fillet(edges, radius=WALL)

        # Dimples for sensor enclosures (top surface), aligned with the reader case
        # feet at (+/-(BASE_W/2 - FEET_INSET), +/-(BASE_L/2 - FEET_INSET)) for stacking
        with Locations((0, 0, lid_thick / 2.0)):
            for x_sign in [-1, 1]:
                for y_sign in [-1, 1]:
                    with Locations((x_sign * (BASE_W / 2.0 - FEET_INSET), y_sign * (BASE_L / 2.0 - FEET_INSET), 0)):
                        Sphere(radius=13.5 / 2.0, mode=Mode.SUBTRACT)

        # Mounting holes with counterbores
        for x_sign in [-1, 1]:
            for y_sign in [-1, 1]:
                with Locations((x_sign * PUMP_BASE_W / 2.0, y_sign * PUMP_BASE_L / 2.0, 0)):
                    Cylinder(radius=3.5 / 2.0, height=lid_thick * 3.0, mode=Mode.SUBTRACT)
                with Locations((x_sign * PUMP_BASE_W / 2.0, y_sign * PUMP_BASE_L / 2.0, lid_thick / 2.0 - 2.0)):
                    Cylinder(radius=6.0 / 2.0, height=4.1, mode=Mode.SUBTRACT)

        # Bottom Indexing Lip with rounded corners matching internal bucket
        lip_w = PUMP_BASE_W - 2 * WALL - 1.0  # 99.0 mm (0.5 mm clearance around 100 mm bucket)
        lip_l = PUMP_BASE_L - 2 * WALL - 1.0
        with BuildPart(mode=Mode.PRIVATE) as lip:
            Box(lip_w, lip_l, local_seal_lip_h + 0.2)
            lip_edges = lip.edges().filter_by(Axis.Z)
            if lip_edges:
                fillet(lip_edges, radius=2.0)
            with BuildPart(mode=Mode.PRIVATE) as lip_cut:
                Box(lip_w - 5.0, lip_l - 5.0, local_seal_lip_h + 1.0)
                cut_edges = lip_cut.edges().filter_by(Axis.Z)
                if cut_edges:
                    fillet(cut_edges, radius=1.0)
            insert(lip_cut.part, mode=Mode.SUBTRACT)

        z_lip_center = -lid_thick / 2.0 - local_seal_lip_h / 2.0 + 0.1
        insert(lip.part.move(Location((0, 0, z_lip_center))), mode=Mode.ADD)

        # Bottom O-Ring Groove (width 2.2mm, depth 1.2mm)
        with BuildPart(mode=Mode.PRIVATE) as groove:
            with BuildSketch() as s_groove:
                RectangleRounded(PUMP_BASE_W - 8.0 + 1.1, PUMP_BASE_L - 8.0 + 1.1, 3.55)
                RectangleRounded(PUMP_BASE_W - 8.0 - 1.1, PUMP_BASE_L - 8.0 - 1.1, 2.45, mode=Mode.SUBTRACT)
            extrude(s_groove.sketch, amount=1.2)
        insert(groove.part.move(Location((0, 0, -lid_thick / 2.0))), mode=Mode.SUBTRACT)

    return p.part

def Housing_Case_Reader():
    """Reader module base case."""
    case_h = READER_CASE_H
    inset_depth = 2.5

    # Pre-construct dimple solid at origin
    s = Solid.make_sphere(radius=13.0/2.0)
    c = Solid.make_cylinder(radius=15.0/2.0, height=3.5 + 0.1).move(Location((0, 0, -3.5/2.0 + 0.1/2.0)))
    inter = s.intersect(c)
    dimple_solid = inter[0] if isinstance(inter, ShapeList) else inter

    with BuildPart(mode=Mode.PRIVATE) as p:
        # Base
        Box(BASE_W + 2*(WALL - inset_depth), BASE_L + 2*(WALL - inset_depth), case_h)
        edges = p.edges().filter_by(Axis.Z)
        if edges:
            fillet(edges, radius=WALL - inset_depth)

        # Bottom edges fillet for rounded corners
        b_edges = [e for e in p.edges() if abs(e.center().Z - (-case_h/2.0)) < 0.01 and e.geom_type == GeomType.LINE]
        if b_edges:
            fillet(b_edges, radius=2.0)

        # Feet Dimples (Truncated sphere)
        for x_sign in [-1, 1]:
            for y_sign in [-1, 1]:
                fx = x_sign * (BASE_W/2.0 - FEET_INSET)
                fy = y_sign * (BASE_L/2.0 - FEET_INSET)
                fz = -case_h/2.0
                with Locations((fx, fy, fz)):
                    insert(dimple_solid, mode=Mode.ADD)

        # Hollow out: upper 2.6 mm keeps 80 x 60 mm lid-lip seat; lower PCB bay widens
        # to 83 x 60 mm (1.0 mm corner fillets) via a 45-deg self-supporting lofted
        # transition (1.5 mm Z height) so there is zero 90-deg print overhang lip.
        with BuildPart(mode=Mode.PRIVATE) as bucket:
            Box(BASE_W - 2*WALL, BASE_L - 2*WALL, case_h)
            bedges = bucket.edges().filter_by(Axis.Z)
            if bedges:
                fillet(bedges, radius=2.0)
        with Locations((0, 0, WALL)):
            insert(bucket.part, mode=Mode.SUBTRACT)

        pcb_bay_top = case_h / 2.0 - 4.1
        pcb_bay_floor = -case_h / 2.0 + WALL
        pcb_bay_h = pcb_bay_top - pcb_bay_floor
        with BuildPart(mode=Mode.PRIVATE) as pcb_bay:
            Box(BASE_W - 2*WALL + 3.0, BASE_L - 2*WALL, pcb_bay_h)
            p_edges = pcb_bay.edges().filter_by(Axis.Z)
            if p_edges:
                fillet(p_edges, radius=1.0)
        with Locations((0, 0, (pcb_bay_top + pcb_bay_floor) / 2.0)):
            insert(pcb_bay.part, mode=Mode.SUBTRACT)

        # 45-deg self-supporting transition from 83 x 60 mm bay up to 80 x 60 mm lid seat
        with BuildPart(mode=Mode.PRIVATE) as bay_chamfer:
            with BuildSketch(Plane.XY.offset(pcb_bay_top)):
                RectangleRounded(BASE_W - 2*WALL + 3.0, BASE_L - 2*WALL, 1.0)
            with BuildSketch(Plane.XY.offset(pcb_bay_top + 1.5)):
                RectangleRounded(BASE_W - 2*WALL, BASE_L - 2*WALL, 2.0)
            loft()
        insert(bay_chamfer.part, mode=Mode.SUBTRACT)

        # Top outer rim fillet
        t_edges = [e for e in p.edges() if abs(e.center().Z - (case_h/2.0)) < 0.01 and e.geom_type == GeomType.LINE and (abs(e.center().X) > 40 or abs(e.center().Y) > 40)]
        if t_edges:
            fillet(t_edges, radius=1.0)

        # PCB Standoffs (Floor / Bottom Lid) aligned to exact MR1.kicad_pcb H6..H9 coords
        # (F.Cu UP: X_cad = X_k - X0, Y_cad = Y_k - Y0)
        standoff_h = READER_STANDOFF_H
        standoff_center_z = -case_h/2.0 + WALL + standoff_h/2.0
        for mx, my in [(-35.025, 24.702), (35.100, 24.952), (-35.247, -15.051), (35.000, -15.048)]:
            with Locations((mx, my, standoff_center_z)):
                Cylinder(radius=6.0/2.0, height=standoff_h, mode=Mode.ADD)
                Cylinder(radius=(2.5 - TOLERANCE)/2.0, height=standoff_h + 2.0, mode=Mode.SUBTRACT)

        # Back Wall Connectivity (single USB-C through-cutout for J3)
        # MR1 drops in with F.Cu facing UP (+Z) and J3 on the +X side (+USB_OFFSET_X)
        # of the +Y back wall. B.Cu sits on the standoff tops, so the F.Cu USB-C
        # receptacle sits at standoff_top + PCB_THICK + USB_C_BODY_H / 2.0.
        usb_fcu_z = -case_h / 2.0 + WALL + standoff_h + PCB_THICK
        usb_z = usb_fcu_z + USB_C_BODY_H / 2.0
        with Locations((USB_OFFSET_X, BASE_L/2.0 - 1.0, usb_z)):
            Box(10.5, WALL*2, 4.0, mode=Mode.SUBTRACT)

        # Corner Lid Mounting Screw Holes
        for x_sign in [-1, 1]:
            for y_sign in [-1, 1]:
                with Locations((x_sign * (BASE_W/2.0 - 2.0), y_sign * (BASE_L/2.0 - 2.0), 0)):
                    Cylinder(radius=3.2/2.0, height=case_h*3.0, mode=Mode.SUBTRACT)

        # Top Knife-Edge Seal
        with Locations((0, 0, case_h/2.0)):
            with BuildSketch():
                Rectangle(BASE_W - 8.0 + SEAL_RADIUS*2, BASE_L - 8.0 + SEAL_RADIUS*2)
                Rectangle(BASE_W - 8.0 - SEAL_RADIUS*2, BASE_L - 8.0 - SEAL_RADIUS*2, mode=Mode.SUBTRACT)
            extrude(amount=SEAL_RADIUS, mode=Mode.ADD)

        # Wire clearance cutouts for internal reader wiring harness
        try:
            from src.assembly import route_spline, get_wiring_routes
            for name, (pts, radius) in get_wiring_routes().items():
                pts_local = [(x, y, z - (PUMP_H + PUMP_LID_THICK + 5.0)) for x, y, z in pts]
                w_cut = route_spline(pts_local, radius + 0.1)
                insert(w_cut, mode=Mode.SUBTRACT)
        except Exception:
            pass

    return p.part

def Housing_Lid_Reader():
    """Top reader module lid with threaded neck (M75 x 8mm thread), inner hex socket,
    hollow internal chamber for tubes and fittings, and rounded corners.
    Includes:
    - 4 vertical fluid pass-through holes (D=10mm at PORT_RADIUS=20mm) into hollow chamber
    - Ribbon cable clearance channel (13.5x3.0mm cavity recessed into hexagon wall at Y=-27.5)
    - 4 horizontal side fluid ports (D=6.35mm at Y = +/-20mm) penetrating into hollow chamber
    - Corner mounting holes matching case at (+/-(BASE_W/2 - 2), +/-(BASE_L/2 - 2)) with counterbores
    - Lower outer wall inset (2.5mm inset on bottom 15mm)
    - Bottom indexing lip and underside O-ring groove
    - Rounded edges and corners for smooth ergonomics
    """
    lid_w = BASE_W + 2*(WALL - 2.5) # 95.0 mm matching case width
    lid_l = BASE_L + 2*(WALL - 2.5) # 75.0 mm matching case length
    lid_thick = 25.0
    ceiling_thick = 5 # Thin ceiling under hex socket leaves 24mm tall hollow bucket
    neck_length = 25.2
    outer_thread_od = 74.5
    depth = THREAD_DEPTH # 4.75 mm depth
    neck_r = outer_thread_od / 2.0 # 37.25 mm (outer thread radius)
    neck_core_r = neck_r - depth   # 32.5 mm (core neck radius)
    pitch = CAP_THREAD_PITCH
    inset_depth = 2.5
    inset_height = 15.0

    with BuildPart(mode=Mode.PRIVATE) as p:
        # 1. Base plate centered at Z = -lid_thick / 2.0 (top surface at Z = 0)
        with Locations((0, 0, -lid_thick / 2.0)):
            Box(lid_w, lid_l, lid_thick)
            edges_z = p.edges().filter_by(Axis.Z)
            if edges_z:
                fillet(edges_z, radius=WALL)

        # 2. Inset indexing lip at bottom extending down to Z = -27.5 (rounded corners
        #    matching Housing_Case_Reader's R=2.0 mm bucket corners for zero corner interference)
        lip_outer_w = BASE_W - 2 * WALL - 0.4
        lip_outer_l = BASE_L - 2 * WALL - 0.4
        lip_inner_w = lip_outer_w - 3.0
        lip_inner_l = lip_outer_l - 3.0
        with BuildPart(mode=Mode.PRIVATE) as lip:
            Box(lip_outer_w, lip_outer_l, SEAL_LIP_H)
            lip_z_edges = lip.edges().filter_by(Axis.Z)
            if lip_z_edges:
                fillet(lip_z_edges, radius=2.0)
            with BuildPart(mode=Mode.PRIVATE) as lip_cut:
                Box(lip_inner_w, lip_inner_l, SEAL_LIP_H + 0.2)
                cut_z_edges = lip_cut.edges().filter_by(Axis.Z)
                if cut_z_edges:
                    fillet(cut_z_edges, radius=1.0)
            insert(lip_cut.part, mode=Mode.SUBTRACT)
        with Locations((0, 0, -lid_thick - SEAL_LIP_H / 2.0 + 0.05)):
            insert(lip.part, mode=Mode.ADD)

        # 3. Fillet top outer perimeter edges of base plate (at Z = 0)
        top_outer_edges = [e for e in p.edges() if abs(e.center().Z) < 0.01 and e.geom_type == GeomType.LINE]
        if top_outer_edges:
            fillet(top_outer_edges, radius=2.5)

        # 4. Hollow internal bucket from Z = -ceiling_thick down to bottom
        bucket_h = lid_thick - ceiling_thick + SEAL_LIP_H + 2.0 # 24.5 mm height
        bucket_z = -ceiling_thick - bucket_h / 2.0
        with BuildPart(mode=Mode.PRIVATE) as bucket:
            Box(lip_inner_w, lip_inner_l, bucket_h)
            bedges = bucket.edges().filter_by(Axis.Z)
            if bedges:
                fillet(bedges, radius=3.0)
        with Locations((0, 0, bucket_z)):
            insert(bucket.part, mode=Mode.SUBTRACT)

        # 5. Neck transition cone (Z: 0 to 5)
        # Base radius clamped to the lid footprint so the shrunk 95 x 75 mm lid
        # never gets an overhanging (floating) cone rim in Y.
        cone_base_r = min(neck_r + 2.5, min(lid_w, lid_l) / 2.0)
        with Locations((0, 0, 2.5)):
            Cone(bottom_radius=cone_base_r, top_radius=neck_r, height=5.0)

        # 6. Neck cylinder core (Z: 5 to 5 + neck_length)
        with Locations((0, 0, 5.0 + neck_length / 2.0)):
            Cylinder(radius=neck_core_r, height=neck_length)

        # 7. External Helical Thread (74.5mm outer OD x 4.75mm depth x 8mm pitch)
        # Inset 0.75 mm from bottom/top of neck so the spiral run-in and run-out
        # fade smoothly into the cylindrical neck before the top rim.
        thread = generate_helical_thread(
            pitch=pitch,
            depth=depth,
            length=neck_length - 1.5,
            core_radius=neck_core_r,
            is_internal=False
        )
        with Locations((0, 0, 5.75)):
            insert(thread, mode=Mode.ADD)

        # 8. Inner Hex Socket Cutout (61mm across corners) starting cleanly at Z = 0.0
        with Locations((0, 0, 0.0)):
            with BuildSketch():
                RegularPolygon(radius=61.0 / 2.0, side_count=6)
            extrude(amount=5.0 + neck_length + 20.0, mode=Mode.SUBTRACT)

        # 9. Vertical Fluid Pass-Through Holes (4x D=13mm through neck/ceiling into hollow interior)
        for a in [ANGLE_FLUID_IN_TOP, ANGLE_FLUID_OUT_TOP, ANGLE_FLUID_IN_BOT, ANGLE_FLUID_OUT_BOT]:
            ang_rad = math.radians(a)
            with Locations((PORT_RADIUS * math.cos(ang_rad), PORT_RADIUS * math.sin(ang_rad), -ceiling_thick/2.0)):
                Cylinder(radius=13.0 / 2.0, height=neck_length + ceiling_thick*3.0, mode=Mode.SUBTRACT)

        # 10. Ribbon Cable Clearance Channel (13.5mm x 3.0mm cavity recessed into hexagon wall at Y = -27.5)
        with Locations((0.0, -27.5, 0.0)):
            Box(13.5, 3.0, 100.0, mode=Mode.SUBTRACT)

        # 10b. Weep holes penetrating the reader lid ceiling into the hollow bucket
        with Locations((0, 0, -ceiling_thick/2.0)):
            insert(Weep_Duct_Holes(height=neck_length + ceiling_thick*3.0), mode=Mode.SUBTRACT)

        # 11. Horizontal Side Fluid Ports (at Y = +/- 20, Z = -13.0mm penetrating into hollow bucket)
        # Includes counterbores for Luer bulkhead panel mount fittings (D=15.0mm, depth=2.5mm)
        for x_wall in [-(lid_w / 2.0), (lid_w / 2.0)]:
            for y_port in [-20.0, 20.0]:
                with Locations((x_wall, y_port, -13.0)):
                    Cylinder(radius=15.0 / 2.0, height=5.0, rotation=(0, 90, 0), mode=Mode.SUBTRACT)
                    Cylinder(radius=6.35 / 2.0, height=WALL * 4.0, rotation=(0, 90, 0), mode=Mode.SUBTRACT)

        # 12. Lower Outer Inset (2.5mm thinned wall on bottom 15mm creating overhang)
        with Locations((0, 0, -lid_thick + inset_height / 2.0)):
            with BuildPart(mode=Mode.PRIVATE) as inset:
                Box(lid_w + 1.0, lid_l + 1.0, inset_height)
                Box(lid_w - 2 * inset_depth, lid_l - 2 * inset_depth, inset_height + 1.0, mode=Mode.SUBTRACT)
            insert(inset.part, mode=Mode.SUBTRACT)

        # 13. Back Wall Connectivity (USB-C cutouts)
        #with Locations((0, lid_l / 2.0, 0)):
        #    with Locations((-15, 0, 0), (15, 0, 0)):
        #        Box(12, WALL * 10, 6, mode=Mode.SUBTRACT)

        # 14. Corner Mounting Holes (with counterbores) matching case at (+/- 53.0, +/- 53.0)
        for x_sign in [-1, 1]:
            for y_sign in [-1, 1]:
                mx = x_sign * (BASE_W / 2.0 - 2.0)
                my = y_sign * (BASE_L / 2.0 - 2.0)
                with Locations((mx, my, -lid_thick / 2.0)):
                    Cylinder(radius=3.5 / 2.0, height=lid_thick * 3.0, mode=Mode.SUBTRACT)
                with Locations((mx, my, -2.5)):
                    Cylinder(radius=6.0 / 2.0, height=5.1, mode=Mode.SUBTRACT)

        # 15. Underside O-Ring Groove (Built at origin, then placed at Z = -lid_thick)
        with BuildPart(mode=Mode.PRIVATE) as ogroove:
            with BuildSketch():
                Rectangle(BASE_W - 8.0 + 1.0, BASE_L - 8.0 + 1.0)
                Rectangle(BASE_W - 8.0 - 1.0, BASE_L - 8.0 - 1.0, mode=Mode.SUBTRACT)
            extrude(amount=1.5)
        with Locations((0, 0, -lid_thick)):
            insert(ogroove.part, mode=Mode.SUBTRACT)

        # Wire clearance cutout for W_USB passing through lower indexing lip
        try:
            from src.assembly import route_spline, get_wiring_routes
            pts_u, r_u = get_wiring_routes()["W_USB"]
            z_lid_world = PUMP_H + PUMP_LID_THICK + 5.0 + 25.0 + READER_CASE_H / 2.0
            pts_local_l = [(x, y, z - z_lid_world) for x, y, z in pts_u]
            w_cut_l = route_spline(pts_local_l, r_u + 0.3)
            insert(w_cut_l, mode=Mode.SUBTRACT)
        except Exception:
            pass


    return p.part
