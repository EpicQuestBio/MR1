#!/usr/bin/env python3
# Created by Lawrence R. Kincheloe III / Molecular Reality Corp (2026).
# Dedicated to the public domain under CC0 1.0 Universal (CC0-1.0).
# SPDX-License-Identifier: CC0-1.0

"""MR1 Nanopore Reader — Photorealistic Fly-Through & Multi-Scale Renderer."""

import os
import sys
import math
import numpy as np
import pyvista as pv
import imageio.v2 as imageio
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from build123d import *

# Ensure src import path
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, REPO_ROOT)

from src.constants import *
from src import stack_spec
from src.housing import Housing_Pump_Case, Housing_Pump_Lid, Housing_Case_Reader, Housing_Lid_Reader
from src.cartridge import (
    Bottom_Pusher_Plate,
    Plate_1_Base_Hex,
    Cast_Nanopore_Wafer_Gasket,
    Fitted_Amplifier_Gasket,
    PTFE_Interposer,
    PCB_Amplifier,
    Rigid_Backing_Anvil,
    PCB_Main_Reader,
    Pressure_Puck,
    Nanopore_Wafer_Silicon,
)
from src.spacers import PP_Shim, Printed_Spacer, Pogo_Pin_Array_Solid
from src.connectors import Luer_Bulkhead_Panel_Mount
from simulations.nanopore_electrokinetics import NanoporeElectrokinetics
from src.torque_cap import Torque_Cap_Outer, Torque_Cap_Inner
from src.assembly import route_spline, route_wiring


def _split_normals(mesh, feature_angle=35.0):
    """Compute smooth vertex normals while splitting across sharp edges."""
    if mesh is None:
        return None
    mesh.compute_normals(
        cell_normals=False,
        point_normals=True,
        split_vertices=True,
        feature_angle=feature_angle,
        inplace=True,
    )
    return mesh


def shape_to_pv_mesh(shape, linear_deflection=0.06, angular_deflection=0.14):
    """Converts a build123d shape (Part/Solid/Compound) into a PyVista PolyData mesh."""
    vertices = []
    triangles = []
    v_offset = 0

    solids = shape.solids() if hasattr(shape, "solids") else [shape]

    for solid in solids:
        try:
            tess = solid.tessellate(linear_deflection, angular_deflection)
            pts, faces = tess[0], tess[1]
            for p in pts:
                vertices.append([p.X, p.Y, p.Z])
            for f in faces:
                triangles.append([3, f[0] + v_offset, f[1] + v_offset, f[2] + v_offset])
            v_offset += len(pts)
        except Exception:
            for face in solid.faces():
                try:
                    ftess = face.tessellate(linear_deflection, angular_deflection)
                    opts, ofaces = ftess[0], ftess[1]
                    for p in opts:
                        vertices.append([p.X, p.Y, p.Z])
                    for f in ofaces:
                        triangles.append([3, f[0] + v_offset, f[1] + v_offset, f[2] + v_offset])
                    v_offset += len(opts)
                except Exception:
                    pass

    if not vertices:
        return None

    faces_array = np.hstack(triangles)
    vertices_array = np.array(vertices, dtype=np.float32)
    mesh = pv.PolyData(vertices_array, faces_array)
    mesh = mesh.clean()
    return _split_normals(mesh)


# Calibrated Phong Studio Materials (works cleanly under multi-point scenelights)
MATERIALS = {
    "housing_pump": {
        "color": "#4B5563",
        "opacity": 1.0,
        "ambient": 0.22,
        "diffuse": 0.78,
        "specular": 0.35,
        "specular_power": 28.0,
        "smooth_shading": True,
    },
    "housing_reader": {
        "color": "#586372",
        "opacity": 1.0,
        "ambient": 0.22,
        "diffuse": 0.78,
        "specular": 0.38,
        "specular_power": 30.0,
        "smooth_shading": True,
    },
    "housing_lid": {
        "color": "#6B7787",
        "opacity": 1.0,
        "ambient": 0.22,
        "diffuse": 0.78,
        "specular": 0.42,
        "specular_power": 32.0,
        "smooth_shading": True,
    },
    "cap_inner": {
        "color": "#9CA8B8",
        "opacity": 1.0,
        "ambient": 0.22,
        "diffuse": 0.76,
        "specular": 0.48,
        "specular_power": 35.0,
        "smooth_shading": True,
    },
    "cap_blue": {
        "color": "#1E88C7",
        "opacity": 1.0,
        "ambient": 0.22,
        "diffuse": 0.75,
        "specular": 0.55,
        "specular_power": 40.0,
        "smooth_shading": True,
    },
    "pcb_fr4_green": {
        "color": "#1E6B3A",
        "opacity": 1.0,
        "ambient": 0.22,
        "diffuse": 0.78,
        "specular": 0.45,
        "specular_power": 35.0,
        "smooth_shading": True,
    },
    "ptfe_white": {
        "color": "#E8EEF2",
        "opacity": 1.0,
        "ambient": 0.25,
        "diffuse": 0.78,
        "specular": 0.25,
        "specular_power": 20.0,
        "smooth_shading": True,
    },
    "anvil_aluminum": {
        "color": "#CBD5E1",
        "opacity": 1.0,
        "ambient": 0.24,
        "diffuse": 0.68,
        "specular": 0.75,
        "specular_power": 55.0,
        "smooth_shading": True,
    },
    "tpu_black": {
        "color": "#2E343B",
        "opacity": 1.0,
        "ambient": 0.20,
        "diffuse": 0.78,
        "specular": 0.22,
        "specular_power": 18.0,
        "smooth_shading": True,
    },
    "polypropylene_grey": {
        "color": "#7A8594",
        "opacity": 1.0,
        "ambient": 0.22,
        "diffuse": 0.78,
        "specular": 0.35,
        "specular_power": 28.0,
        "smooth_shading": True,
    },
    "silicone_translucent": {
        "color": "#B8DCF0",
        "opacity": 0.55,
        "ambient": 0.25,
        "diffuse": 0.72,
        "specular": 0.45,
        "specular_power": 30.0,
        "smooth_shading": True,
    },
    "tubing_clear": {
        "color": "#8FD3F4",
        "opacity": 0.50,
        "ambient": 0.28,
        "diffuse": 0.70,
        "specular": 0.65,
        "specular_power": 45.0,
        "smooth_shading": True,
    },
    "wiring_copper": {
        "color": "#C87D3B",
        "opacity": 1.0,
        "ambient": 0.22,
        "diffuse": 0.70,
        "specular": 0.80,
        "specular_power": 55.0,
        "smooth_shading": True,
    },
    "gold_metal": {
        "color": "#F5C542",
        "opacity": 1.0,
        "ambient": 0.25,
        "diffuse": 0.65,
        "specular": 0.88,
        "specular_power": 65.0,
        "smooth_shading": True,
    },
    "silicon_wafer": {
        "color": "#4D6278",
        "opacity": 1.0,
        "ambient": 0.22,
        "diffuse": 0.68,
        "specular": 0.85,
        "specular_power": 70.0,
        "smooth_shading": True,
    },
    "sin_membrane": {
        "color": "#29A8F0",
        "opacity": 0.88,
        "ambient": 0.28,
        "diffuse": 0.72,
        "specular": 0.65,
        "specular_power": 50.0,
        "smooth_shading": True,
    },
    "lipid_membrane": {
        "color": "#E8873A",
        "opacity": 0.82,
        "ambient": 0.26,
        "diffuse": 0.74,
        "specular": 0.35,
        "specular_power": 25.0,
        "smooth_shading": True,
    },
    "solder_tin": {
        "color": "#D4DBE4",
        "opacity": 1.0,
        "ambient": 0.25,
        "diffuse": 0.65,
        "specular": 0.80,
        "specular_power": 55.0,
        "smooth_shading": True,
    },
}


def _add_styled_mesh(plotter, mesh, mat):
    """Add a PyVista mesh using calibrated Phong shading parameters."""
    if mesh is None:
        return
    plotter.add_mesh(
        mesh,
        color=mat["color"],
        opacity=mat["opacity"],
        ambient=mat["ambient"],
        diffuse=mat["diffuse"],
        specular=mat["specular"],
        specular_power=mat["specular_power"],
        smooth_shading=mat["smooth_shading"],
    )


# --- Multi-Scale Nanopore Substrate Models ---

def create_silicon_die_500um_mesh():
    """500 um thick Silicon Die (4.0 x 4.0 x 0.5 mm) with open through-etched KOH pit."""
    with BuildPart(mode=Mode.PRIVATE) as p:
        Box(4.0, 4.0, 0.5)
        # Through-etched tapered KOH pit open at the top so the suspended membrane is visible
        Cone(bottom_radius=0.35, top_radius=1.15, height=0.52, mode=Mode.SUBTRACT)
        top_edges = [
            e for e in p.edges()
            if abs(e.center().Z - 0.25) < 0.02 and e.geom_type == GeomType.CIRCLE
        ]
        if top_edges:
            chamfer(top_edges, length=0.04)
    return shape_to_pv_mesh(p.part, linear_deflection=0.02, angular_deflection=0.08)


def create_thinned_membrane_200nm_mesh():
    """10x10 um x 200 nm Silicon Nitride (SiNx) thinned membrane window with 100 nm central nanopore."""
    with BuildPart(mode=Mode.PRIVATE) as p:
        Box(1.1, 1.1, 0.04)
        Cylinder(radius=0.14, height=0.1, mode=Mode.SUBTRACT)
        pore_edges = [e for e in p.edges() if e.geom_type == GeomType.CIRCLE]
        if pore_edges:
            chamfer(pore_edges, length=0.008)
    return shape_to_pv_mesh(p.part, linear_deflection=0.015, angular_deflection=0.06)


def create_pore_100um_mesh():
    """100 um micro-aperture substrate model with chamfered aperture."""
    with BuildPart(mode=Mode.PRIVATE) as p:
        Cylinder(radius=2.0, height=0.22)
        Cylinder(radius=0.55, height=0.4, mode=Mode.SUBTRACT)
        rim_edges = [e for e in p.edges() if e.geom_type == GeomType.CIRCLE]
        if rim_edges:
            chamfer(rim_edges, length=0.03)
    return shape_to_pv_mesh(p.part, linear_deflection=0.02, angular_deflection=0.08)


def create_pore_1nm_mesh():
    """1 nm sub-nanometer / biological channel substrate model embedded in lipid membrane."""
    with BuildPart(mode=Mode.PRIVATE) as p:
        Cylinder(radius=1.5, height=0.10)
        Cylinder(radius=0.36, height=0.26)
        Cylinder(radius=0.09, height=0.40, mode=Mode.SUBTRACT)
        rim_edges = [e for e in p.edges() if e.geom_type == GeomType.CIRCLE]
        if rim_edges:
            chamfer(rim_edges, length=0.015)
    return shape_to_pv_mesh(p.part, linear_deflection=0.015, angular_deflection=0.06)


def create_nanopore_wafer_mesh():
    """Generates the nanopore wafer silicon mesh from the canonical source model."""
    return shape_to_pv_mesh(Nanopore_Wafer_Silicon())


def ease_out_cubic(x):
    """Cubic easing function for smooth deceleration."""
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def transform_mesh(mesh, final_pos, explode_offset, final_rot=0.0, explode_rot=0.0, progress=1.0):
    """Interpolates mesh position and rotation from exploded state to assembled state."""
    if mesh is None:
        return None
    m = mesh.copy()
    e = 1.0 - ease_out_cubic(progress)

    pos = np.array(final_pos, dtype=float) + np.array(explode_offset, dtype=float) * e
    rot = final_rot + explode_rot * e

    if abs(rot) > 1e-3:
        m.rotate_z(rot, inplace=True)
    m.translate(pos, inplace=True)
    return m


def _load_kicad_reader_pcb_mesh():
    """Load real KiCad MR1 PCB STL aligned to CAD board center (F.Cu UP, J3 at +X/+Y)."""
    stl_path = os.path.join(REPO_ROOT, "exports", "reader", "PCB_Main_Reader_kicad.stl")
    if os.path.exists(stl_path):
        try:
            m = pv.read(stl_path)
            m.translate((-73.5997, 60.5483, 0.0), inplace=True)
            # KiCad STL uses Y_stl = -Y_k; flip Y -> +Y_cad and restore outward winding
            m.scale([1.0, -1.0, 1.0], inplace=True)
            m.flip_faces(inplace=True)
            return _split_normals(m.clean())
        except Exception:
            pass
    return shape_to_pv_mesh(PCB_Main_Reader())


def _build_visual_tubing(z_reader_lid):
    """Build smooth tubing splines connecting Pump Case side ports to Reader Lid bulkheads."""
    z_pump_port = 0.0
    z_lid_port = z_reader_lid - 13.0
    x_pump = PUMP_BASE_W / 2.0 + WALL  # 60.0 mm
    x_lid_bulkhead = BASE_W / 2.0 + (WALL - 2.5) + 7.5  # 55.0 mm
    r_tube = 2.4

    routes = [
        # Right Front: Pump +X,-20 -> Reader +X,-20
        [
            (x_pump - 2.0, -20.0, z_pump_port),
            (x_pump + 18.0, -20.0, z_pump_port + 8.0),
            (x_lid_bulkhead + 18.0, -20.0, z_lid_port - 10.0),
            (x_lid_bulkhead - 2.0, -20.0, z_lid_port),
        ],
        # Left Front: Pump -X,-20 -> Reader -X,-20
        [
            (-(x_pump - 2.0), -20.0, z_pump_port),
            (-(x_pump + 18.0), -20.0, z_pump_port + 8.0),
            (-(x_lid_bulkhead + 18.0), -20.0, z_lid_port - 10.0),
            (-(x_lid_bulkhead - 2.0), -20.0, z_lid_port),
        ],
        # Right Back: Pump +X,+20 -> Reader +X,+20
        [
            (x_pump - 2.0, 20.0, z_pump_port),
            (x_pump + 18.0, 20.0, z_pump_port + 8.0),
            (x_lid_bulkhead + 18.0, 20.0, z_lid_port - 10.0),
            (x_lid_bulkhead - 2.0, 20.0, z_lid_port),
        ],
        # Left Back: Pump -X,+20 -> Reader -X,+20
        [
            (-(x_pump - 2.0), 20.0, z_pump_port),
            (-(x_pump + 18.0), 20.0, z_pump_port + 8.0),
            (-(x_lid_bulkhead + 18.0), 20.0, z_lid_port - 10.0),
            (-(x_lid_bulkhead - 2.0), 20.0, z_lid_port),
        ],
    ]
    solids = [route_spline(pts, r_tube) for pts in routes]
    return shape_to_pv_mesh(Compound(children=solids))


_BASE_MESH_CACHE = None


def _get_base_meshes():
    """Build and tessellate all static CAD meshes once across all animation frames."""
    global _BASE_MESH_CACHE
    if _BASE_MESH_CACHE is None:
        z_reader_case = PUMP_H / 2.0 + PUMP_LID_THICK + READER_CASE_H / 2.0
        z_reader_lid = z_reader_case + 25.0 + READER_CASE_H / 2.0

        # Build the 4 Luer bulkheads at their exact lid side-port positions
        lid_half_w = BASE_W / 2.0 + (WALL - 2.5)  # 47.5 mm
        luer_parts = []
        for x_wall, rot_y in [(lid_half_w, 90), (-lid_half_w, -90)]:
            for y_port in [-20.0, 20.0]:
                luer_parts.append(
                    Luer_Bulkhead_Panel_Mount().move(
                        Location((x_wall, y_port, 0.0)) * Rotation(0, rot_y, 0)
                    )
                )

        _BASE_MESH_CACHE = {
            "pump_case": shape_to_pv_mesh(Housing_Pump_Case()),
            "pump_lid": shape_to_pv_mesh(Housing_Pump_Lid()),
            "reader_case": shape_to_pv_mesh(Housing_Case_Reader()),
            "reader_lid": shape_to_pv_mesh(Housing_Lid_Reader()),
            "luer_bulkheads": shape_to_pv_mesh(Compound(children=luer_parts)),
            "cap_inner": shape_to_pv_mesh(Torque_Cap_Inner()),
            "cap_outer": shape_to_pv_mesh(Torque_Cap_Outer()),
            "bpp": shape_to_pv_mesh(Bottom_Pusher_Plate()),
            "p1": shape_to_pv_mesh(Plate_1_Base_Hex()),
            "g1": shape_to_pv_mesh(Fitted_Amplifier_Gasket()),
            "interposer": shape_to_pv_mesh(PTFE_Interposer()),
            "g2": shape_to_pv_mesh(Cast_Nanopore_Wafer_Gasket()),
            "wafer": create_nanopore_wafer_mesh(),
            "pp_shim": shape_to_pv_mesh(PP_Shim()),
            "printed_spacer": shape_to_pv_mesh(Printed_Spacer(height=3.6)),
            "pogo_array": shape_to_pv_mesh(Pogo_Pin_Array_Solid(compressed=True)),
            "pcb_amp": shape_to_pv_mesh(PCB_Amplifier(flipped=True, thickness=1.5)),
            "anvil": shape_to_pv_mesh(Rigid_Backing_Anvil(thickness=ANVIL_THICK)),
            "puck": shape_to_pv_mesh(Pressure_Puck()),
            "pcb_reader": _load_kicad_reader_pcb_mesh(),
            "tubes": _build_visual_tubing(z_reader_lid),
            "wires": shape_to_pv_mesh(route_wiring()),
        }
    return {k: (v.copy() if v is not None else None) for k, v in _BASE_MESH_CACHE.items()}


def _assembly_z_layout():
    """Return exact touching Z positions matching src/assembly.py."""
    z_pump_case = 0.0
    z_pump_lid = PUMP_H / 2.0 + PUMP_LID_THICK / 2.0
    z_reader_case = PUMP_H / 2.0 + PUMP_LID_THICK + READER_CASE_H / 2.0
    z_reader_lid = z_reader_case + 25.0 + READER_CASE_H / 2.0
    z_pcb_reader = z_reader_case - READER_CASE_H / 2.0 + WALL + READER_STANDOFF_H
    z_cap = z_reader_lid + 5.75 + 2.0

    z = z_reader_lid
    z_bpp = z
    z += PP_H
    z_p1 = z
    z += PLATE_THICK
    z_g1 = z
    z += GASKET_THICK
    z_interposer = z
    z += PCB_THIN
    z_g2 = z
    z += GASKET_THICK
    z_shim = z
    z += stack_spec.PP_SHIM
    z_spacer = z
    z += 3.6
    z_amp = z
    z += 1.5
    z_anvil = z
    z += ANVIL_THICK
    z_puck = z + PUCK_H / 2.0

    return {
        "z_pump_case": z_pump_case,
        "z_pump_lid": z_pump_lid,
        "z_reader_case": z_reader_case,
        "z_reader_lid": z_reader_lid,
        "z_luer": z_reader_lid - 13.0,
        "z_pcb_reader": z_pcb_reader,
        "z_cap": z_cap,
        "z_bpp": z_bpp,
        "z_p1": z_p1,
        "z_g1": z_g1,
        "z_interposer": z_interposer,
        "z_g2": z_g2,
        "z_wafer": z_interposer + PCB_THIN + 0.4,
        "z_shim": z_shim,
        "z_spacer": z_spacer,
        "z_pogo": z_interposer + PCB_THIN,
        "z_amp": z_amp,
        "z_anvil": z_anvil,
        "z_puck": z_puck,
    }


def build_reverse_explosion_scene(progress, cartridge_only=False):
    """Generates MR1 system components interpolated at assembly state progress in [0.0, 1.0]."""
    m = _get_base_meshes()
    z = _assembly_z_layout()
    components = []

    if not cartridge_only:
        components.extend([
            (transform_mesh(m["pump_case"], (0, 0, z["z_pump_case"]), (0, 0, -55), 0.0, 0.0, progress), MATERIALS["housing_pump"]),
            (transform_mesh(m["pump_lid"], (0, 0, z["z_pump_lid"]), (0, 0, -25), 0.0, 0.0, progress), MATERIALS["housing_pump"]),
        ])

    components.extend([
        (transform_mesh(m["reader_case"], (0, 0, z["z_reader_case"]), (0, 0, -10), 0.0, 0.0, progress), MATERIALS["housing_reader"]),
        (transform_mesh(m["pcb_reader"], (0, 0, z["z_pcb_reader"]), (-55, 0, 12), 0.0, 0.0, progress), MATERIALS["pcb_fr4_green"]),
        (transform_mesh(m["reader_lid"], (0, 0, z["z_reader_lid"]), (0, 0, 26), 0.0, 0.0, progress), MATERIALS["housing_lid"]),
        (transform_mesh(m["luer_bulkheads"], (0, 0, z["z_luer"]), (0, 0, 26), 0.0, 0.0, progress), MATERIALS["solder_tin"]),
        (transform_mesh(m["bpp"], (0, 0, z["z_bpp"]), (0, 0, 38), 0.0, 0.0, progress), MATERIALS["tpu_black"]),
        (transform_mesh(m["p1"], (0, 0, z["z_p1"]), (0, 0, 44), 0.0, 0.0, progress), MATERIALS["polypropylene_grey"]),
        (transform_mesh(m["g1"], (0, 0, z["z_g1"]), (0, 0, 50), 0.0, 0.0, progress), MATERIALS["silicone_translucent"]),
        (transform_mesh(m["interposer"], (0, 0, z["z_interposer"]), (0, 0, 56), 0.0, 0.0, progress), MATERIALS["ptfe_white"]),
        (transform_mesh(m["g2"], (0, 0, z["z_g2"]), (0, 0, 62), 0.0, 0.0, progress), MATERIALS["silicone_translucent"]),
        (transform_mesh(m["wafer"], (0, 0, z["z_wafer"]), (0, 0, 65), 0.0, 0.0, progress), MATERIALS["silicon_wafer"]),
        (transform_mesh(m["pp_shim"], (0, 0, z["z_shim"]), (0, 0, 68), 0.0, 0.0, progress), MATERIALS["polypropylene_grey"]),
        (transform_mesh(m["printed_spacer"], (0, 0, z["z_spacer"]), (0, 0, 72), 0.0, 0.0, progress), MATERIALS["polypropylene_grey"]),
        (transform_mesh(m["pogo_array"], (0, 0, z["z_pogo"]), (0, 0, 74), 0.0, 0.0, progress), MATERIALS["gold_metal"]),
        (transform_mesh(m["pcb_amp"], (0, 0, z["z_amp"]), (0, 0, 78), 0.0, 0.0, progress), MATERIALS["pcb_fr4_green"]),
        (transform_mesh(m["anvil"], (0, 0, z["z_anvil"]), (0, 0, 84), 0.0, 0.0, progress), MATERIALS["anvil_aluminum"]),
        (transform_mesh(m["puck"], (0, 0, z["z_puck"]), (0, 0, 90), 0.0, 0.0, progress), MATERIALS["tpu_black"]),
        (transform_mesh(m["cap_inner"], (0, 0, z["z_cap"]), (0, 0, 94), 180.0, 180.0, progress), MATERIALS["cap_inner"]),
        (transform_mesh(m["cap_outer"], (0, 0, z["z_cap"]), (0, 0, 102), 0.0, 180.0, progress), MATERIALS["cap_blue"]),
    ])

    if not cartridge_only and progress > 0.65:
        alpha = (progress - 0.65) / 0.35
        components.append((transform_mesh(m["tubes"], (0, 0, 0), (0, 0, 0), progress=alpha), MATERIALS["tubing_clear"]))
        components.append((transform_mesh(m["wires"], (0, 0, 0), (0, 0, 0), progress=alpha), MATERIALS["wiring_copper"]))

    return components


def setup_plotter():
    """Configures PyVista Plotter with 4-point studio lighting and 1080p SSAA canvas."""
    plotter = pv.Plotter(off_screen=True, window_size=[1920, 1080])
    plotter.set_background("#161B22", top="#26303D")
    plotter.enable_anti_aliasing("ssaa")
    plotter.remove_all_lights()

    lights = [
        pv.Light(position=(320, 260, 380), focal_point=(0, 0, 48), intensity=1.25, color="#FFF8EE", light_type="scenelight"),
        pv.Light(position=(-280, -220, 220), focal_point=(0, 0, 48), intensity=0.65, color="#9CC2FF", light_type="scenelight"),
        pv.Light(position=(-100, -360, 260), focal_point=(0, 0, 48), intensity=1.00, color="#E6EEF8", light_type="scenelight"),
        pv.Light(position=(0, 120, -240), focal_point=(0, 0, 48), intensity=0.35, color="#A0B4C8", light_type="scenelight"),
    ]
    for lgt in lights:
        plotter.add_light(lgt)

    return plotter


_SIGNAL_CACHE = {}


def generate_simulated_signal_trace(pore_diam_nm, num_pts=400):
    """Generates deterministic seeded waveform for smooth non-flickering oscilloscope scrolling."""
    if pore_diam_nm not in _SIGNAL_CACHE:
        rng = np.random.default_rng(42 + int(pore_diam_nm * 10))
        sim = NanoporeElectrokinetics(pore_diameter_nm=pore_diam_nm)
        base = sim.calculate_baseline_current(180.0)
        i0 = base["i_baseline_pa"]

        current = i0 + rng.normal(0.0, abs(i0) * 0.018, num_pts)
        unit = "pA"
        if abs(i0) >= 1000.0:
            current /= 1000.0
            i0 /= 1000.0
            unit = "nA"
        if abs(i0) >= 1000.0:
            current /= 1000.0
            i0 /= 1000.0
            unit = "uA"

        if pore_diam_nm <= 200.0:
            block = sim.calculate_dna_blockade(180.0, "dsDNA" if pore_diam_nm > 2.0 else "ssDNA")
            delta_i = block["blockade_depth_pa"]
            if unit == "nA":
                delta_i /= 1000.0
            elif unit == "uA":
                delta_i /= 1e6
            for start, width in [(55, 16), (145, 22), (245, 14), (330, 18)]:
                current[start:start + width] -= delta_i

        _SIGNAL_CACHE[pore_diam_nm] = (current, unit, i0)
    return _SIGNAL_CACHE[pore_diam_nm]


def draw_signal_overlay(image_array, title, pore_diam_nm, frame_idx=0):
    """Draws a smooth scrolling oscilloscope HUD overlay on the PyVista frame."""
    full_current, unit, i0 = generate_simulated_signal_trace(pore_diam_nm, num_pts=400)
    win = 180
    offset = (frame_idx * 2) % (len(full_current) - win)
    current_vals = full_current[offset:offset + win]
    time_ms = np.linspace(0, 10, win)

    fig, ax = plt.subplots(figsize=(4.2, 2.2), dpi=100)
    fig.patch.set_facecolor("#0B0E11")
    fig.patch.set_alpha(0.88)

    ax.set_facecolor("#12161A")
    ax.plot(time_ms, current_vals, color="#00FFCC", linewidth=1.6)
    ax.set_title(title, color="#FFFFFF", fontsize=9, fontweight="bold", pad=4)
    ax.set_xlabel("Time (ms)", color="#8A9BA8", fontsize=7)
    ax.set_ylabel(f"Current ({unit})", color="#8A9BA8", fontsize=7)
    ax.tick_params(colors="#8A9BA8", labelsize=6)
    for spine in ax.spines.values():
        spine.set_color("#2A323D")
    ax.grid(True, color="#1E2631", linestyle="--", linewidth=0.5)

    info_text = f"Pore: {pore_diam_nm:g} nm | Baseline: {i0:.1f} {unit}"
    ax.text(
        0.04, 0.08, info_text, transform=ax.transAxes, color="#FFD700",
        fontsize=7, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#12161A", edgecolor="#2A323D", alpha=0.92),
    )

    plt.tight_layout()
    fig.canvas.draw()
    rgba_buf = fig.canvas.buffer_rgba()
    overlay_img = Image.frombuffer("RGBA", fig.canvas.get_width_height(), rgba_buf, "raw", "RGBA", 0, 1)
    plt.close(fig)

    base_img = Image.fromarray(image_array)
    w_base, h_base = base_img.size
    w_over, h_over = overlay_img.size
    base_img.paste(overlay_img, (w_base - w_over - 24, h_base - h_over - 24), overlay_img)
    return np.array(base_img)


def save_animation(frames, output_webm, output_gif, fps=24):
    """Save 1080p VP9 WebM and crisp 960x540 adaptive-palette GIF."""
    imageio.mimsave(output_webm, frames, fps=fps, codec="vp9", quality=7, macro_block_size=1)
    gif_frames = [
        Image.fromarray(f).resize((960, 540), Image.Resampling.LANCZOS).convert(
            "P", palette=Image.Palette.ADAPTIVE, colors=256
        )
        for f in frames
    ]
    gif_frames[0].save(
        output_gif,
        save_all=True,
        append_images=gif_frames[1:],
        optimize=True,
        duration=int(round(1000 / fps)),
        loop=0,
    )


def render_shot1_reverse_explosion(output_webm, output_gif, num_frames=120):
    """Renders Shot 1: Reverse Explosion where all components fly in and assemble."""
    print("Generating Shot 1: Reverse Explosion Assembly...")
    plotter = setup_plotter()
    frames = []
    focal_center = np.array([0.0, 0.0, 42.0])

    for frame in range(num_frames):
        t = frame / max(1, num_frames - 1)
        asm_t = min(1.0, t / 0.78)
        plotter.clear_actors()

        for mesh, mat in build_reverse_explosion_scene(progress=asm_t):
            _add_styled_mesh(plotter, mesh, mat)

        angle = 2.0 * math.pi * t + math.pi / 4.0
        radius = 480.0 - 125.0 * ease_out_cubic(t)
        cam_z = 175.0 - 35.0 * ease_out_cubic(t)
        cam_pos = [
            focal_center[0] + radius * math.cos(angle),
            focal_center[1] + radius * math.sin(angle),
            cam_z,
        ]
        plotter.camera_position = [cam_pos, focal_center, [0, 0, 1]]
        plotter.render()
        frames.append(plotter.screenshot(return_img=True))

        if frame % 30 == 0:
            print(f"  Shot 1: Frame {frame}/{num_frames}")

    plotter.close()
    save_animation(frames, output_webm, output_gif, fps=24)
    print("Shot 1 Complete!\n")


def render_shot2_nanopore_zoom(output_webm, output_gif, num_frames=120):
    """Renders Shot 2: Deep zoom into etched KOH silicon pit -> suspended SiNx membrane -> 100 nm pore."""
    print("Generating Shot 2: Nanopore Zoom (500 um die -> KOH pit -> 100 nm pore)...")
    plotter = setup_plotter()
    frames = []

    die_mesh = create_silicon_die_500um_mesh()
    mem_mesh = create_thinned_membrane_200nm_mesh()
    mem_mesh.translate((0.0, 0.0, -0.18), inplace=True)

    _add_styled_mesh(plotter, die_mesh, MATERIALS["silicon_wafer"])
    _add_styled_mesh(plotter, mem_mesh, MATERIALS["sin_membrane"])

    focal_point = np.array([0.0, 0.0, -0.18])

    for frame in range(num_frames):
        t = frame / max(1, num_frames - 1)
        dist = 11.5 * ((2.1 / 11.5) ** ease_out_cubic(t))
        angle = math.pi / 4.0 + math.pi * 0.65 * t

        cam_pos = [
            focal_point[0] + dist * math.cos(angle),
            focal_point[1] + dist * math.sin(angle),
            focal_point[2] + dist * 0.85,
        ]
        plotter.camera_position = [cam_pos, focal_point, [0, 0, 1]]
        plotter.render()

        img = plotter.screenshot(return_img=True)
        frames.append(draw_signal_overlay(img, "100 nm Pore in 200 nm SiNx Membrane", pore_diam_nm=100.0, frame_idx=frame))

        if frame % 30 == 0:
            print(f"  Shot 2: Frame {frame}/{num_frames}")

    plotter.close()
    save_animation(frames, output_webm, output_gif, fps=24)
    print("Shot 2 Complete!\n")


def render_shot3_scale_showcase(output_webm, output_gif, num_frames=120):
    """Renders Shot 3: Pores from 100 um down to 1 nm with clean normals & scrolling signal HUD."""
    print("Generating Shot 3: Scale Showcase (100 um -> 100 nm -> 1 nm)...")
    frames = []

    scales = [
        ("100 um Micro-Aperture", 100000.0, create_pore_100um_mesh(), MATERIALS["polypropylene_grey"]),
        ("100 nm Solid-State Pore (SiNx)", 100.0, create_thinned_membrane_200nm_mesh(), MATERIALS["sin_membrane"]),
        ("1 nm Biological Channel (Lipid)", 1.0, create_pore_1nm_mesh(), MATERIALS["lipid_membrane"]),
    ]

    frames_per_scale = max(2, num_frames // len(scales))

    for scale_idx, (title, pore_nm, mesh, mat) in enumerate(scales):
        plotter = setup_plotter()
        _add_styled_mesh(plotter, mesh, mat)
        focal_pt = np.array([0.0, 0.0, 0.0])

        for f in range(frames_per_scale):
            t = f / max(1, frames_per_scale - 1)
            angle = 2.0 * math.pi * t
            dist = 5.2 if pore_nm > 1000.0 else (2.2 if pore_nm > 10.0 else 1.4)

            cam_pos = [
                focal_pt[0] + dist * math.cos(angle),
                focal_pt[1] + dist * math.sin(angle),
                focal_pt[2] + dist * 0.65,
            ]
            plotter.camera_position = [cam_pos, focal_pt, [0, 0, 1]]
            plotter.render()

            img = plotter.screenshot(return_img=True)
            frames.append(draw_signal_overlay(img, title, pore_diam_nm=pore_nm, frame_idx=f))

        plotter.close()
        print(f"  Shot 3: Completed scale {scale_idx + 1}/{len(scales)} ({title})")

    save_animation(frames, output_webm, output_gif, fps=24)
    print("Shot 3 Complete!\n")


def render_shot4_assembled_orbit(output_webm, output_gif, num_frames=120):
    """Renders Shot 4: 360-degree studio orbit of the fully assembled MR1 device."""
    print("Generating Shot 4: Assembled Device 360 Orbit...")
    plotter = setup_plotter()
    frames = []
    focal_center = np.array([0.0, 0.0, 42.0])

    for mesh, mat in build_reverse_explosion_scene(progress=1.0):
        _add_styled_mesh(plotter, mesh, mat)

    for frame in range(num_frames):
        t = frame / max(1, num_frames - 1)
        angle = 2.0 * math.pi * t + math.pi / 6.0
        radius = 355.0
        cam_z = 138.0 + 18.0 * math.sin(2.0 * math.pi * t)

        cam_pos = [
            focal_center[0] + radius * math.cos(angle),
            focal_center[1] + radius * math.sin(angle),
            cam_z,
        ]
        plotter.camera_position = [cam_pos, focal_center, [0, 0, 1]]
        plotter.render()
        frames.append(plotter.screenshot(return_img=True))

    plotter.close()
    save_animation(frames, output_webm, output_gif, fps=24)
    print("Shot 4 Complete!\n")


def render_shot5_exploded_flythrough(output_webm, output_gif, num_frames=120):
    """Renders Shot 5: Exploded Reader Module & Cartridge stack fly-through."""
    print("Generating Shot 5: Reader Cartridge Exploded Fly-Through...")
    plotter = setup_plotter()
    frames = []
    focal_center = np.array([0.0, 0.0, 110.0])

    for mesh, mat in build_reverse_explosion_scene(progress=0.15, cartridge_only=True):
        _add_styled_mesh(plotter, mesh, mat)

    for frame in range(num_frames):
        t = frame / max(1, num_frames - 1)
        angle = 2.0 * math.pi * t + math.pi / 4.0
        radius = 315.0 - 40.0 * math.sin(math.pi * t)
        cam_z = 175.0 + 25.0 * math.cos(2.0 * math.pi * t)

        cam_pos = [
            focal_center[0] + radius * math.cos(angle),
            focal_center[1] + radius * math.sin(angle),
            cam_z,
        ]
        plotter.camera_position = [cam_pos, focal_center, [0, 0, 1]]
        plotter.render()
        frames.append(plotter.screenshot(return_img=True))

    plotter.close()
    save_animation(frames, output_webm, output_gif, fps=24)
    print("Shot 5 Complete!\n")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="MR1 Photorealistic Fly-Through & Multi-Scale Renderer")
    parser.add_argument("--test", action="store_true", help="Run fast dry-run test (8 frames/shot)")
    parser.add_argument("--frames", type=int, default=120, help="Frames per shot (default: 120)")
    args = parser.parse_args()

    num_frames = 8 if args.test else args.frames
    os.makedirs("renders", exist_ok=True)

    render_shot1_reverse_explosion("renders/nanopore_reverse_explosion.webm", "renders/nanopore_reverse_explosion.gif", num_frames=num_frames)
    render_shot2_nanopore_zoom("renders/nanopore_wafer_zoom.webm", "renders/nanopore_wafer_zoom.gif", num_frames=num_frames)
    render_shot3_scale_showcase("renders/nanopore_scale_showcase.webm", "renders/nanopore_scale_showcase.gif", num_frames=num_frames)
    render_shot4_assembled_orbit("renders/mr1_device_assembled_orbit.webm", "renders/mr1_device_assembled_orbit.gif", num_frames=num_frames)
    render_shot5_exploded_flythrough("renders/nanopore_exploded_flythrough.webm", "renders/nanopore_exploded_flythrough.gif", num_frames=num_frames)

    print("All photorealistic fly-through renders completed successfully!")


if __name__ == "__main__":
    main()
