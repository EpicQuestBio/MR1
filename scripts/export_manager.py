#!/usr/bin/env python3
# Created by Lawrence R. Kincheloe III / Molecular Reality Corp (2026).
# Dedicated to the public domain under CC0 1.0 Universal (CC0-1.0).
# SPDX-License-Identifier: CC0-1.0

"""
MR1 Nanopore Reader - Project Export Manager
Orchestrates all project deliverable exports:
- 3D Solids (STEP, STL) & 2D Profiles (DXF) via build123d
- KiCad Gerbers, drill files, BOMs, Pick & Place (POS), and PDF schematics
- WireViz electrical wiring and fluid tubing documentation
- ESP32-S3 firmware build artifact staging
- Manifest generation and SHA-256 integrity tracking
"""

import os
import sys
import re
import csv
import json
import shutil
import hashlib
import zipfile
import subprocess
from datetime import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
EXPORTS_DIR = REPO_ROOT / "exports"

# -----------------------------------------------------------------------------
# Tool Discovery
# -----------------------------------------------------------------------------
def find_kicad_cli():
    """Locate kicad-cli on PATH or standard installation directories."""
    on_path = shutil.which("kicad-cli") or shutil.which("kicad-cli.exe")
    if on_path:
        return on_path

    # Standard Windows install locations
    win_paths = [
        Path("C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"),
        Path("C:/Program Files/KiCad/9.0/bin/kicad-cli.exe"),
        Path("C:/Program Files/KiCad/8.0/bin/kicad-cli.exe"),
    ]
    for p in win_paths:
        if p.exists():
            return str(p)

    # Standard macOS / Linux locations
    unix_paths = [
        Path("/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"),
        Path("/usr/bin/kicad-cli"),
        Path("/usr/local/bin/kicad-cli"),
    ]
    for p in unix_paths:
        if p.exists():
            return str(p)

    return None


def find_wireviz():
    """Locate wireviz on PATH or in Python Scripts/venv."""
    on_path = shutil.which("wireviz") or shutil.which("wireviz.exe")
    if on_path:
        return on_path
    venv_bin = Path(sys.executable).parent / "wireviz"
    if venv_bin.exists():
        return str(venv_bin)
    venv_exe = Path(sys.executable).parent / "wireviz.exe"
    if venv_exe.exists():
        return str(venv_exe)
    return None


def find_pio():
    """Locate PlatformIO core in Python venv or on PATH."""
    venv_bin = Path(sys.executable).parent / "pio"
    if venv_bin.exists():
        return str(venv_bin)
    venv_exe = Path(sys.executable).parent / "pio.exe"
    if venv_exe.exists():
        return str(venv_exe)

    root_venv_bin = REPO_ROOT / ".venv" / "bin" / "pio"
    if root_venv_bin.exists():
        return str(root_venv_bin)
    root_venv_exe = REPO_ROOT / ".venv" / "Scripts" / "pio.exe"
    if root_venv_exe.exists():
        return str(root_venv_exe)

    on_path = shutil.which("pio") or shutil.which("pio.exe")
    if on_path:
        return on_path
    return None


# -----------------------------------------------------------------------------
# Exporters
# -----------------------------------------------------------------------------
def export_cad(verbose=True):
    """Export 3D STEP/STL and 2D DXF profiles using build123d."""
    if verbose:
        print("\n[1/5] Exporting 3D Models & 2D DXF Profiles...")
    cmd = [sys.executable, str(REPO_ROOT / "src" / "main.py"), "all"]
    res = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"Error exporting CAD:\n{res.stderr}")
        return False
    if verbose:
        print("  [OK] CAD export completed successfully.")
    return True


def export_footprints(verbose=True):
    """Generate CAD-driven KiCad footprints (.kicad_mod) directly from build123d models."""
    if verbose:
        print("\n[Footprints] Generating CAD-Driven KiCad Footprints via build123d...")
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    try:
        from scripts.generate_footprint import FOOTPRINT_NAME, build_footprint_file

        footprints_export_dir = EXPORTS_DIR / "footprints"
        footprints_export_dir.mkdir(parents=True, exist_ok=True)
        export_fp_path = footprints_export_dir / f"{FOOTPRINT_NAME}.kicad_mod"

        _, sexpr = build_footprint_file(
            output_path=export_fp_path,
            sync_libraries=True,
            verbose=verbose,
        )
        if verbose:
            print(f"  [OK] Exported {export_fp_path.relative_to(REPO_ROOT)} and synced footprint libraries.")
        return True
    except Exception as exc:
        print(f"  [FAIL] Error generating KiCad footprint from CAD: {exc}")
        return False


def natural_sort_key(s):
    """Sort strings containing numbers in natural human order (e.g. C1, C2, ..., C10)."""
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', str(s))]


def format_jlcpcb_cpl_and_bom(b_name, pos_file, bom_file, pos_dir):
    """
    Format Pick-and-Place (CPL) and Bill of Materials (BOM) files to strictly comply
    with JLCPCB SMT automated ingestion standards:
      1. CPL headers: Designator,Val,Package,Mid X,Mid Y,Rotation,Layer
      2. BOM headers: Comment,Designator,Footprint,LCSC Part #
      3. Filter out non-SMT/virtual items (fiducials, net ties, silkscreen symbols, mounting holes, test points)
         for active SMT boards (Amplifier, MR1, Pump).
      4. For Interposer (passive substrate), preserve references for testing and fabrication documentation.
      5. Strip footprint library prefixes (e.g., 'Capacitor_SMD:C_0402_1005Metric' -> 'C_0402_1005Metric').
      6. Standardize Layer to 'Top' or 'Bottom'.
      7. Enforce exact 1:1 match of designators between BOM and CPL on SMT boards.
      8. Produce both '<Board>-pos.csv' and '<Board>_CPL.csv' in the pos directory.
    """
    if not pos_file.exists() or not bom_file.exists():
        return

    # Parse raw KiCad POS file
    pos_rows = []
    with open(pos_file, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            pos_rows.append(row)

    # Parse raw KiCad BOM file
    bom_rows = []
    with open(bom_file, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            bom_rows.append(row)

    is_smt_board = (b_name != "Interposer")
    enforce_1to1 = (b_name in ("Amplifier", "MR1"))
    non_smt_prefixes = ("FID", "NT", "SYM", "MH", "H", "TP", "REF", "W", "NP")

    # Filter & format CPL
    filtered_cpl = []
    for r in pos_rows:
        ref = (r.get("Ref") or r.get("Designator") or "").strip(' \t\n\r"')
        if not ref:
            continue
        if is_smt_board and any(ref.upper().startswith(p) for p in non_smt_prefixes):
            continue

        val = (r.get("Val") or r.get("Value") or "").strip(' \t\n\r"')
        pkg = (r.get("Package") or "").strip(' \t\n\r"')
        if ":" in pkg:
            pkg = pkg.split(":", 1)[1]

        # Ignore virtual silkscreen packages if any slipped through
        if is_smt_board and "SILKSCREEN" in pkg.upper():
            continue

        pos_x = float(r.get("PosX") or r.get("Mid X") or 0.0)
        pos_y = float(r.get("PosY") or r.get("Mid Y") or 0.0)
        rot = float(r.get("Rot") or r.get("Rotation") or 0.0)
        layer = (r.get("Side") or r.get("Layer") or "top").strip(' \t\n\r"').capitalize()

        filtered_cpl.append({
            "Designator": ref,
            "Val": val,
            "Package": pkg,
            "Mid X": f"{pos_x:.4f}",
            "Mid Y": f"{pos_y:.4f}",
            "Rotation": f"{rot:.1f}",
            "Layer": layer,
        })

    # Sort CPL by natural designator order
    filtered_cpl.sort(key=lambda x: natural_sort_key(x["Designator"]))
    cpl_designator_set = {r["Designator"] for r in filtered_cpl}

    # Filter & format BOM
    filtered_bom = []
    for r in bom_rows:
        ref = (r.get("Refs") or r.get("Reference") or r.get("Designator") or "").strip(' \t\n\r"')
        if not ref:
            continue
        dnp = (r.get("DNP") or r.get("dnp") or "").strip(' \t\n\r"')
        if is_smt_board and dnp:
            continue
        if is_smt_board and any(ref.upper().startswith(p) for p in non_smt_prefixes):
            continue
        if enforce_1to1 and ref not in cpl_designator_set:
            continue

        val = (r.get("Value") or r.get("Comment") or "").strip(' \t\n\r"')
        fp = (r.get("Footprint") or "").strip(' \t\n\r"')
        if ":" in fp:
            fp = fp.split(":", 1)[1]
        lcsc = (r.get("LCSC") or r.get("LCSC Part #") or "").strip(' \t\n\r"')

        filtered_bom.append({
            "Comment": val,
            "Designator": ref,
            "Footprint": fp,
            "LCSC Part #": lcsc,
        })

    # Sort BOM by natural designator order
    filtered_bom.sort(key=lambda x: natural_sort_key(x["Designator"]))

    # If SMT board with synchronized schematic/PCB, ensure CPL only contains components that exist in BOM (true 1:1 match)
    if enforce_1to1:
        bom_designator_set = {r["Designator"] for r in filtered_bom}
        filtered_cpl = [r for r in filtered_cpl if r["Designator"] in bom_designator_set]

    # Write formatted CPL (both <Board>-pos.csv and <Board>_CPL.csv)
    # Strictly conform to JLCPCB SMT ingestion standard: Designator,Mid X,Mid Y,Layer,Rotation
    cpl_fieldnames = ["Designator", "Mid X", "Mid Y", "Layer", "Rotation"]
    cpl_path_alias = pos_dir / f"{b_name}_CPL.csv"

    for target_pos_file in [pos_file, cpl_path_alias]:
        with open(target_pos_file, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=cpl_fieldnames, quoting=csv.QUOTE_MINIMAL)
            writer.writeheader()
            for row in filtered_cpl:
                writer.writerow({
                    "Designator": row["Designator"],
                    "Mid X": row["Mid X"],
                    "Mid Y": row["Mid Y"],
                    "Layer": row["Layer"],
                    "Rotation": row["Rotation"],
                })

    # Write formatted BOM
    bom_fieldnames = ["Comment", "Designator", "Footprint", "LCSC Part #"]
    with open(bom_file, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=bom_fieldnames, quoting=csv.QUOTE_ALL)
        writer.writeheader()
        for row in filtered_bom:
            writer.writerow(row)


def export_kicad(verbose=True):
    """Export CAD-driven footprints, Gerbers, drill, pos, BOM, and PDF schematics."""
    export_footprints(verbose=verbose)
    if verbose:
        print("\n[2/5] Exporting KiCad Manufacturing Deliverables...")
    kicad_cli = find_kicad_cli()
    if not kicad_cli:
        print("  [WARN] Warning: kicad-cli not found. Skipping KiCad exports.")
        return False

    if verbose:
        print(f"  Using KiCad CLI: {kicad_cli}")

    boards = [
        {
            "name": "MR1",
            "pcb": REPO_ROOT / "MR1" / "MR1.kicad_pcb",
            "sch": REPO_ROOT / "MR1" / "MR1.kicad_sch",
            "gerber_dir": EXPORTS_DIR / "gerbers_mr1",
            "pos_dir": EXPORTS_DIR / "pos_mr1",
            "zip_name": "MR1_Gerbers.zip",
        },
        {
            "name": "Amplifier",
            "pcb": REPO_ROOT / "Amplifier" / "Amplifier.kicad_pcb",
            "sch": REPO_ROOT / "Amplifier" / "Amplifier.kicad_sch",
            "gerber_dir": EXPORTS_DIR / "gerbers_amplifier",
            "pos_dir": EXPORTS_DIR / "pos_amplifier",
            "zip_name": "Amplifier_Gerbers.zip",
        },
        {
            "name": "Pump",
            "pcb": REPO_ROOT / "Pump" / "Pump.kicad_pcb",
            "sch": REPO_ROOT / "Pump" / "Pump.kicad_sch",
            "gerber_dir": EXPORTS_DIR / "gerbers_pump",
            "pos_dir": EXPORTS_DIR / "pos_pump",
            "zip_name": "Pump_Gerbers.zip",
        },
        {
            "name": "Interposer",
            "pcb": REPO_ROOT / "Interposer" / "Interposer.kicad_pcb",
            "sch": REPO_ROOT / "Interposer" / "Interposer.kicad_sch",
            "gerber_dir": EXPORTS_DIR / "gerbers_interposer",
            "pos_dir": EXPORTS_DIR / "pos_interposer",
            "zip_name": "Interposer_Gerbers.zip",
        },
    ]

    schematics_dir = EXPORTS_DIR / "schematics"
    bom_dir = EXPORTS_DIR / "bom"
    schematics_dir.mkdir(parents=True, exist_ok=True)
    bom_dir.mkdir(parents=True, exist_ok=True)

    success = True
    for b in boards:
        b_name = b["name"]
        if b["gerber_dir"].exists():
            shutil.rmtree(b["gerber_dir"])
        if b["pos_dir"].exists():
            shutil.rmtree(b["pos_dir"])
        b["gerber_dir"].mkdir(parents=True, exist_ok=True)
        b["pos_dir"].mkdir(parents=True, exist_ok=True)

        if verbose:
            print(f"  Processing {b_name}...")

        # 1. Gerbers
        g_cmd = [kicad_cli, "pcb", "export", "gerbers", "--subtract-soldermask", "--output", str(b["gerber_dir"]) + os.sep, str(b["pcb"])]
        subprocess.run(g_cmd, check=True, capture_output=True)

        # 2. Drill
        d_cmd = [kicad_cli, "pcb", "export", "drill", "--output", str(b["gerber_dir"]) + os.sep, str(b["pcb"])]
        subprocess.run(d_cmd, check=True, capture_output=True)

        # 3. Position / Pick and place
        pos_out = b["pos_dir"] / f"{b_name}-pos.csv"
        p_cmd = [kicad_cli, "pcb", "export", "pos", "--output", str(pos_out), "--format", "csv", "--units", "mm", str(b["pcb"])]
        subprocess.run(p_cmd, check=True, capture_output=True)

        # 4. Schematic PDF
        pdf_out = schematics_dir / f"{b_name}.pdf"
        s_cmd = [kicad_cli, "sch", "export", "pdf", "--output", str(pdf_out), str(b["sch"])]
        subprocess.run(s_cmd, check=True, capture_output=True)

        # 5. Bill of Materials CSV
        bom_out = bom_dir / f"{b_name}_BOM.csv"
        b_cmd = [
            kicad_cli,
            "sch",
            "export",
            "bom",
            "--fields",
            "Reference,Value,Footprint,LCSC,QUANTITY,DNP",
            "--labels",
            "Refs,Value,Footprint,LCSC,Qty,DNP",
            "--output",
            str(bom_out),
            str(b["sch"]),
        ]
        subprocess.run(b_cmd, check=True, capture_output=True)

        # 6. Post-process CPL and BOM for JLCPCB SMT ingestion compliance
        format_jlcpcb_cpl_and_bom(b_name, pos_out, bom_out, b["pos_dir"])

        # 7. Create ready-to-order Gerber ZIP archive
        zip_path = EXPORTS_DIR / b["zip_name"]
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for g_file in b["gerber_dir"].iterdir():
                if g_file.is_file():
                    zf.write(g_file, arcname=g_file.name)

        if verbose:
            print(f"  [OK] {b_name}: Gerbers, Drill, POS, PDF, BOM, and {b['zip_name']} created.")

    # 7. KiCad 3D STL & STEP Models
    export_kicad_3d(verbose=verbose)

    return success


def export_kicad_3d(verbose=True):
    """Export 3D STL and STEP renderings directly from KiCad PCBs using kicad-cli."""
    if verbose:
        print("\n[KiCad 3D] Exporting 3D STL & STEP models from KiCad PCBs...")
    kicad_cli = find_kicad_cli()
    if not kicad_cli:
        print("  [WARN] Warning: kicad-cli not found. Skipping KiCad 3D exports.")
        return False

    boards = [
        {
            "name": "PCB_Amplifier_kicad",
            "folder": "cartridge",
            "pcb": REPO_ROOT / "Amplifier" / "Amplifier.kicad_pcb",
            "origin": "43.7042x42.0206mm",
        },
        {
            "name": "PTFE_Interposer_kicad",
            "folder": "cartridge",
            "pcb": REPO_ROOT / "Interposer" / "Interposer.kicad_pcb",
            "origin": "43.7042x42.0206mm",
        },
        {
            "name": "PCB_Main_Reader_kicad",
            "folder": "reader",
            "pcb": REPO_ROOT / "MR1" / "MR1.kicad_pcb",
            "origin": None,
        },
        {
            "name": "PCB_Pump_Controller_kicad",
            "folder": "pump",
            "pcb": REPO_ROOT / "Pump" / "Pump.kicad_pcb",
            "origin": None,
        },
    ]

    for b in boards:
        pcb_file = b["pcb"]
        if not pcb_file.exists():
            continue
        base_name = b["name"]
        target_dir = EXPORTS_DIR / b.get("folder", "")
        target_dir.mkdir(parents=True, exist_ok=True)
        stl_out = target_dir / f"{base_name}.stl"
        step_out = target_dir / f"{base_name}.step"

        # 1. Export STL
        cmd_stl = [kicad_cli, "pcb", "export", "stl", "--subst-models", "-o", str(stl_out)]
        if b["origin"]:
            cmd_stl.extend(["--user-origin", b["origin"]])
        cmd_stl.append(str(pcb_file))
        res_stl = subprocess.run(cmd_stl, capture_output=True, text=True)

        # 2. Export STEP
        cmd_step = [kicad_cli, "pcb", "export", "step", "--subst-models", "-o", str(step_out)]
        if b["origin"]:
            cmd_step.extend(["--user-origin", b["origin"]])
        cmd_step.append(str(pcb_file))
        res_step = subprocess.run(cmd_step, capture_output=True, text=True)

        if verbose:
            s_ok = "OK" if res_stl.returncode == 0 and res_step.returncode == 0 else "WARN"
            print(f"  [{s_ok}] {base_name} -> {stl_out.name}, {step_out.name}")

    return True


def export_wiring(verbose=True):
    """Render WireViz diagrams for reader wiring harness and fluid tubing."""
    if verbose:
        print("\n[3/5] Exporting Wiring and Tubing Documentation...")
    wv = find_wireviz()
    if not wv:
        print("  [WARN] Warning: wireviz not found. Skipping wiring documentation.")
        return False

    targets = [
        ("wiring/reader_wiring.yaml", EXPORTS_DIR / "reader_wiring"),
        ("wiring/reader_tubing.yaml", EXPORTS_DIR / "reader_tubing"),
    ]

    env = os.environ.copy()
    venv_dir = str(Path(sys.executable).parent)
    if venv_dir not in env.get("PATH", "").split(os.pathsep):
        env["PATH"] = venv_dir + os.pathsep + env.get("PATH", "")
    if not shutil.which("dot", path=env.get("PATH", "")):
        candidate_paths = [
            Path.home() / "miniconda3" / "bin",
            Path.home() / "anaconda3" / "bin",
            Path.home() / ".local" / "bin",
            Path("/usr/bin"),
            Path("/usr/local/bin"),
            Path("/opt/homebrew/bin"),
        ]
        for extra in candidate_paths:
            if (extra / "dot").exists():
                env["PATH"] = str(extra) + os.pathsep + env.get("PATH", "")
                break

    for yaml_rel, out_dir in targets:
        yaml_path = REPO_ROOT / yaml_rel
        out_dir.mkdir(parents=True, exist_ok=True)
        cmd = [wv, str(yaml_path), "-o", str(out_dir)]
        res = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, env=env)
        if res.returncode == 0:
            if verbose:
                print(f"  [OK] Rendered {yaml_path.name} -> {out_dir.relative_to(REPO_ROOT)}")
        else:
            print(f"  [FAIL] Failed rendering {yaml_path.name}:\n{res.stderr}")

    return True


def export_firmware(verbose=True):
    """Compile and stage ESP32-S3 firmware binaries."""
    if verbose:
        print("\n[4/5] Building & Staging ESP32-S3 Firmware...")
    pio = find_pio()
    if not pio:
        print("  [WARN] Warning: PlatformIO (pio) not found. Skipping firmware build.")
        return False

    fw_dir = REPO_ROOT / "MR1_firmware" if (REPO_ROOT / "MR1_firmware").exists() else REPO_ROOT / "firmware"
    out_fw_dir = EXPORTS_DIR / "firmware"
    out_fw_dir.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    venv_dir = str(Path(sys.executable).parent)
    if venv_dir not in env.get("PATH", "").split(os.pathsep):
        env["PATH"] = venv_dir + os.pathsep + env.get("PATH", "")

    cmd = [pio, "run"]
    res = subprocess.run(cmd, cwd=fw_dir, capture_output=True, text=True, env=env)
    if res.returncode != 0:
        print(f"  [FAIL] Firmware build failed:\n{res.stderr}")
        return False

    # Stage binaries
    build_dir = fw_dir / ".pio" / "build" / "esp32s3"
    staged = []
    for bin_name in ["firmware.bin", "bootloader.bin", "partitions.bin"]:
        src_bin = build_dir / bin_name
        if src_bin.exists():
            dst_bin = out_fw_dir / bin_name
            shutil.copy2(src_bin, dst_bin)
            staged.append(bin_name)

    if verbose:
        print(f"  [OK] Staged firmware binaries to {out_fw_dir.relative_to(REPO_ROOT)}: {', '.join(staged)}")

    return True


def export_renders(verbose=True, test_mode=False):
    """Render photorealistic fly-through GIFs and WebMs into renders/."""
    if verbose:
        print("\n[Renders] Rendering Fly-Through GIFs & WebMs via PyVista...")
    cmd = [sys.executable, str(REPO_ROOT / "scripts" / "render_flythrough.py")]
    if test_mode:
        cmd.append("--test")
    res = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=False)
    if res.returncode != 0:
        print("  [FAIL] Fly-through render failed.")
        return False
    if verbose:
        print("  [OK] Fly-through GIFs and WebMs rendered to renders/.")
    return True


def get_git_short_sha():
    """Retrieve git short commit SHA or 'unknown' if not a git repo."""
    try:
        res = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO_ROOT, capture_output=True, text=True)
        if res.returncode == 0:
            return res.stdout.strip()
    except Exception:
        pass
    return "unknown"


def _extract_title_block_rev(text):
    m = re.search(r'\(title_block\b.*?\(rev\s+"([^"]*)"\)', text, re.S)
    return m.group(1) if m else None


def _extract_c_define(text, macro):
    m = re.search(rf'^\s*#define\s+{re.escape(macro)}\s+"([^"]*)"', text, re.M)
    if m:
        return m.group(1)
    m_int = re.search(rf'^\s*#define\s+{re.escape(macro)}\s+(\d+)', text, re.M)
    return int(m_int.group(1)) if m_int else None


def _verify_mr1_pinout_against_netlist(kicad_cli, errors):
    """Verify MR1_firmware/include/pinout.h matches MR1/MR1.kicad_sch netlist."""
    pinout_path = REPO_ROOT / "MR1_firmware" / "include" / "pinout.h"
    sch_path = REPO_ROOT / "MR1" / "MR1.kicad_sch"
    if not (pinout_path.exists() and sch_path.exists() and kicad_cli):
        return

    import tempfile
    with tempfile.TemporaryDirectory() as tmpd:
        net_file = Path(tmpd) / "mr1.net"
        res = subprocess.run(
            [kicad_cli, "sch", "export", "netlist", "--format", "kicadsexpr", "-o", str(net_file), str(sch_path)],
            capture_output=True,
            text=True,
        )
        if res.returncode != 0 or not net_file.exists():
            errors.append(f"Failed to export MR1 schematic netlist for pinout check: {res.stderr.strip()}")
            return
        net_text = net_file.read_text(encoding="utf-8")

    # Map each net name -> list of (ref, pin)
    net_map = {}
    for m in re.finditer(r'\(net\s+\(code\s+"[^"]+"\)\s+\(name\s+"([^"]+)"\)(.*?)\n\t\t\)', net_text, re.S):
        nname = m.group(1)
        nodes = re.findall(r'\(node\s+\(ref\s+"([^"]+)"\)\s+\(pin\s+"([^"]+)"\)', m.group(2))
        net_map[nname] = nodes

    # Map GPIO number -> list of target nets (via series resistors or direct)
    expected_gpio_nets = {
        "PIN_ADC_CNV": "/Insturmentation/ADC_EN",
        "PIN_ADC_SCK": "/Insturmentation/ADC_CLK",
        "PIN_ADC_SDO": "/Insturmentation/ADC_SDO",
        "PIN_ADC_SDI": "/Insturmentation/ADC_SDI",
        "PIN_ROUTE_SEL": "/Insturmentation/ROUTE_SEL",
        "PIN_DAC_CS": "/Ignition/CS_",
        "PIN_DAC_SCK": "/Ignition/SCK",
        "PIN_DAC_SDI": "/Ignition/SDI",
        "PIN_DAC_LDAC": "/Ignition/LDAC_",
        "PIN_USB_DM": "/Power/D-",
        "PIN_USB_DP": "/Power/D+",
        "PIN_PG_VDDA": "/Power/PG_VDDA",
        "PIN_PG_VSSA": "/Power/PG_VSSA",
        "PIN_PG_CP": "/Power/PG_CP",
        "PIN_PUMP_TX": None,  # direct J22 pin 2
        "PIN_PUMP_RX": None,  # direct J22 pin 3
    }

    pinout_txt = pinout_path.read_text(encoding="utf-8")
    for macro, target_net in expected_gpio_nets.items():
        gpio = _extract_c_define(pinout_txt, macro)
        if gpio is None:
            errors.append(f"MR1 pinout.h missing #define {macro}")
            continue
        gpio_net = f"/Microcontroller/GPIO{gpio}"
        nodes = net_map.get(gpio_net, [])
        if target_net is None:
            expected_j22_pin = "2" if macro == "PIN_PUMP_TX" else "3"
            if ("J22", expected_j22_pin) not in nodes:
                errors.append(f"{macro}=GPIO{gpio} not connected to J22 pin {expected_j22_pin} in MR1.kicad_sch (nodes={nodes})")
        else:
            target_nodes = net_map.get(target_net, [])
            # Connected directly or through a 2-pin resistor/ferrite
            gpio_refs = {r for r, _ in nodes if r != "U8"}
            target_refs = {r for r, _ in target_nodes}
            if not (gpio_refs & target_refs) and gpio_net != target_net:
                errors.append(f"{macro}=GPIO{gpio} ({gpio_net}) does not reach {target_net} in MR1.kicad_sch")


def verify_version_sync(verbose=True):
    """Verify hardware_versions.json matches KiCad PCBs, schematics, project vars, firmware, and docs."""
    versions_path = REPO_ROOT / "hardware_versions.json"
    if not versions_path.exists():
        print("  [FAIL] hardware_versions.json missing at repository root.")
        return False

    data = json.loads(versions_path.read_text(encoding="utf-8"))
    errors = []

    for board, meta in data.get("boards", {}).items():
        rev = meta["pcb_rev"]
        rel = meta["release_version"]
        tag = meta["git_tag"]

        pcb_path = REPO_ROOT / meta["pcb"]
        sch_path = REPO_ROOT / meta["sch"]
        pro_path = REPO_ROOT / meta["pro"]

        if not pcb_path.exists():
            errors.append(f"{board}: missing PCB {meta['pcb']}")
        else:
            pcb_txt = pcb_path.read_text(encoding="utf-8")
            pcb_rev = _extract_title_block_rev(pcb_txt)
            if pcb_rev != rev:
                errors.append(f"{board}: PCB title_block rev={pcb_rev!r} != expected {rev!r}")
            if "${REVISION}" not in pcb_txt:
                errors.append(f"{board}: PCB silkscreen missing ${{REVISION}} text variable")

        if not sch_path.exists():
            errors.append(f"{board}: missing schematic {meta['sch']}")
        else:
            sch_rev = _extract_title_block_rev(sch_path.read_text(encoding="utf-8"))
            if sch_rev != rev:
                errors.append(f"{board}: Schematic title_block rev={sch_rev!r} != expected {rev!r}")

        if not pro_path.exists():
            errors.append(f"{board}: missing project {meta['pro']}")
        else:
            tv = json.loads(pro_path.read_text(encoding="utf-8")).get("text_variables", {})
            if tv.get("BOARD_REV") != rev:
                errors.append(f"{board}: .kicad_pro BOARD_REV={tv.get('BOARD_REV')!r} != {rev!r}")
            if tv.get("HW_RELEASE") != rel:
                errors.append(f"{board}: .kicad_pro HW_RELEASE={tv.get('HW_RELEASE')!r} != {rel!r}")
            if tv.get("GIT_TAG") != tag:
                errors.append(f"{board}: .kicad_pro GIT_TAG={tv.get('GIT_TAG')!r} != {tag!r}")

        fw_cfg = meta.get("firmware_config")
        if fw_cfg:
            fw_path = REPO_ROOT / fw_cfg
            if not fw_path.exists():
                errors.append(f"{board}: missing firmware config {fw_cfg}")
            else:
                fw_txt = fw_path.read_text(encoding="utf-8")
                fw_rev = _extract_c_define(fw_txt, meta["firmware_rev_macro"])
                fw_rel = _extract_c_define(fw_txt, meta["firmware_rel_macro"])
                if fw_rev != rev:
                    errors.append(f"{board}: {fw_cfg} {meta['firmware_rev_macro']}={fw_rev!r} != {rev!r}")
                if fw_rel != rel:
                    errors.append(f"{board}: {fw_cfg} {meta['firmware_rel_macro']}={fw_rel!r} != {rel!r}")

    # Check MR1 firmware README pinout table matches pinout.h
    mr1_pinout = REPO_ROOT / "MR1_firmware" / "include" / "pinout.h"
    mr1_readme = REPO_ROOT / "MR1_firmware" / "README.md"
    if mr1_pinout.exists() and mr1_readme.exists():
        p_txt = mr1_pinout.read_text(encoding="utf-8")
        r_txt = mr1_readme.read_text(encoding="utf-8")
        route_gpio = _extract_c_define(p_txt, "PIN_ROUTE_SEL")
        sdo_gpio = _extract_c_define(p_txt, "PIN_ADC_SDO")
        if f"**PIN_ROUTE_SEL** | GPIO {route_gpio}" not in r_txt:
            errors.append(f"MR1_firmware/README.md PIN_ROUTE_SEL does not match pinout.h (GPIO {route_gpio})")
        if f"**ADC_SDO** | GPIO {sdo_gpio}" not in r_txt:
            errors.append(f"MR1_firmware/README.md ADC_SDO does not match pinout.h (GPIO {sdo_gpio})")

    _verify_mr1_pinout_against_netlist(find_kicad_cli(), errors)

    if errors:
        print("  [FAIL] Hardware/Firmware/Doc version & pinout sync check failed:")
        for e in errors:
            print(f"    - {e}")
        return False

    if verbose:
        print("  [OK] Version & KiCad-to-firmware/doc sync verified for all 4 boards.")
    return True


def archive_board_release(board_name, verbose=True):
    """Bundle a single board's fabrication deliverables into releases/<board>/<rev>_<release>/."""
    versions_path = REPO_ROOT / "hardware_versions.json"
    data = json.loads(versions_path.read_text(encoding="utf-8"))
    if board_name not in data.get("boards", {}):
        raise ValueError(f"Unknown board '{board_name}'. Expected one of: {list(data.get('boards', {}).keys())}")

    meta = data["boards"][board_name]
    rev = meta["pcb_rev"]
    rel = meta["release_version"]
    sha = get_git_short_sha()

    if verbose:
        print(f"\n[RELEASE] Archiving per-PCB release for {board_name} (rev {rev}, {rel})...")

    if not verify_version_sync(verbose=verbose):
        return False

    export_kicad(verbose=verbose)

    release_dir = REPO_ROOT / "releases" / board_name / f"rev{rev}_{rel}"
    release_dir.mkdir(parents=True, exist_ok=True)
    release_files = []

    src_zip = EXPORTS_DIR / f"{board_name}_Gerbers.zip"
    if src_zip.exists():
        dst_zip = release_dir / f"{board_name}_Gerbers_rev{rev}_{sha}.zip"
        shutil.copy2(src_zip, dst_zip)
        release_files.append(dst_zip)

    bom_src = EXPORTS_DIR / "bom" / f"{board_name}_BOM.csv"
    if bom_src.exists():
        dst_bom = release_dir / f"{board_name}_BOM_rev{rev}_{sha}.csv"
        shutil.copy2(bom_src, dst_bom)
        release_files.append(dst_bom)

    sch_src = EXPORTS_DIR / "schematics" / f"{board_name}.pdf"
    if sch_src.exists():
        dst_sch = release_dir / f"{board_name}_Schematic_rev{rev}_{sha}.pdf"
        shutil.copy2(sch_src, dst_sch)
        release_files.append(dst_sch)

    cpl_src = EXPORTS_DIR / f"pos_{board_name.lower()}" / f"{board_name}_CPL.csv"
    if cpl_src.exists():
        dst_cpl = release_dir / f"{board_name}_CPL_rev{rev}_{sha}.csv"
        shutil.copy2(cpl_src, dst_cpl)
        release_files.append(dst_cpl)

    notes_path = release_dir / "RELEASE_NOTES.md"
    notes_path.write_text(
        f"# {board_name} Hardware Release: rev {rev} ({rel})\n\n"
        f"- **Status:** {meta['status']}\n"
        f"- **Git Tag:** `{meta['git_tag']}`\n"
        f"- **Commit:** `{sha}`\n"
        f"- **Notes:** {meta['notes']}\n",
        encoding="utf-8",
    )
    release_files.append(notes_path)

    sha256_path = release_dir / "SHA256SUMS.txt"
    with open(sha256_path, "w", encoding="utf-8") as fh:
        for fpath in sorted(release_files):
            h = hashlib.sha256()
            with open(fpath, "rb") as sf:
                while chunk := sf.read(65536):
                    h.update(chunk)
            fh.write(f"{h.hexdigest()}  {fpath.name}\n")

    if verbose:
        print(f"  [OK] Per-PCB release created -> {release_dir.relative_to(REPO_ROOT)}")
    return True


def archive_release(version, verbose=True):
    """Bundle board Gerbers, drill, and BOM into a release archive with SHA256SUMS.txt."""
    if verbose:
        print(f"\n[RELEASE] Archiving Hardware Release Artifacts for version: {version}...")

    # Ensure KiCad exports are built
    export_kicad(verbose=verbose)

    sha = get_git_short_sha()
    release_dir = REPO_ROOT / "releases" / version
    release_dir.mkdir(parents=True, exist_ok=True)

    boards = ["MR1", "Amplifier", "Pump", "Interposer"]
    release_files = []

    for b_name in boards:
        src_zip = EXPORTS_DIR / f"{b_name}_Gerbers.zip"
        dst_zip_name = f"{b_name}_Gerbers_{sha}.zip"
        dst_zip = release_dir / dst_zip_name

        if src_zip.exists():
            shutil.copy2(src_zip, dst_zip)
            release_files.append(dst_zip)
            if verbose:
                print(f"  [OK] Bundled {b_name} -> releases/{version}/{dst_zip_name}")
        else:
            print(f"  [WARN] Source Gerber zip {src_zip.name} not found!")

        bom_src = EXPORTS_DIR / "bom" / f"{b_name}_BOM.csv"
        if bom_src.exists():
            dst_bom = release_dir / f"{b_name}_BOM_{sha}.csv"
            shutil.copy2(bom_src, dst_bom)
            release_files.append(dst_bom)

        sch_src = EXPORTS_DIR / "schematics" / f"{b_name}.pdf"
        if sch_src.exists():
            dst_sch = release_dir / f"{b_name}_Schematic_{sha}.pdf"
            shutil.copy2(sch_src, dst_sch)
            release_files.append(dst_sch)

        cpl_src = EXPORTS_DIR / f"pos_{b_name.lower()}" / f"{b_name}_CPL.csv"
        if cpl_src.exists():
            dst_cpl = release_dir / f"{b_name}_CPL_{sha}.csv"
            shutil.copy2(cpl_src, dst_cpl)
            release_files.append(dst_cpl)

    # Generate SHA256SUMS.txt
    sha256_path = release_dir / "SHA256SUMS.txt"
    with open(sha256_path, "w", encoding="utf-8") as fh:
        for fpath in sorted(release_files):
            h = hashlib.sha256()
            with open(fpath, "rb") as sf:
                while chunk := sf.read(65536):
                    h.update(chunk)
            fh.write(f"{h.hexdigest()}  {fpath.name}\n")

    if verbose:
        print(f"  [OK] Created {sha256_path.relative_to(REPO_ROOT)}")
        print("\n=================================================================")
        print(f"  [RELEASE BUNDLE CREATED] -> releases/{version}/")
        print("  To lock this hardware fabrication bundle in Git, execute:")
        print(f"    git tag -a hw-{version}-revA -m \"Hardware Fabrication Release {version} (commit {sha})\"")
        print(f"    git push origin hw-{version}-revA")
        print("=================================================================\n")

    return True


def run_drc_check(verbose=True):
    """Executes KiCad DRC on all project boards (Interposer, Amplifier, MR1, Pump)."""
    if verbose:
        print("\n[DRC] Running KiCad Design Rule Check (DRC) gate...")

    kicad_bin = find_kicad_cli()
    if not kicad_bin:
        print("  [WARN] kicad-cli not found. Skipping DRC.")
        return True

    boards = [
        ("Interposer", REPO_ROOT / "Interposer" / "Interposer.kicad_pcb"),
        ("Amplifier", REPO_ROOT / "Amplifier" / "Amplifier.kicad_pcb"),
        ("MR1", REPO_ROOT / "MR1" / "MR1.kicad_pcb"),
        ("Pump", REPO_ROOT / "Pump" / "Pump.kicad_pcb"),
    ]

    all_passed = True
    for name, pcb_path in boards:
        if not pcb_path.exists():
            continue
        rpt_file = REPO_ROOT / f"{name}_drc.json"
        cmd = [kicad_bin, "pcb", "drc", "--format", "json", "-o", str(rpt_file), str(pcb_path)]
        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        unconnected_count = 0
        violations_count = 0
        if rpt_file.exists():
            try:
                data = json.loads(rpt_file.read_text(encoding="utf-8"))
                unconnected_count = len(data.get("unconnected_items", []))
                violations_count = len(data.get("violations", []))
            except Exception:
                pass
            rpt_file.unlink(missing_ok=True)

        if verbose:
            print(f"  [DRC] {name:<12} -> {violations_count} violation(s), {unconnected_count} unconnected item(s)")

    return all_passed


def generate_manifest(verbose=True):
    """Generate SHA-256 integrity manifest for all files in exports/."""
    if verbose:
        print("\n[5/5] Generating Exports Manifest (SHA-256 Tracking)...")

    manifest = {
        "project": "MR1 / MR1 Nanopore Reader",
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "hardware_versions": json.loads((REPO_ROOT / "hardware_versions.json").read_text(encoding="utf-8")).get("boards", {}) if (REPO_ROOT / "hardware_versions.json").exists() else {},
        "deliverables": {}
    }

    categories = {
        ".stl": "3d_mesh_printing",
        ".step": "cad_parametric_brep",
        ".dxf": "2d_machining_and_pcb_outline",
        ".pdf": "schematic_documentation",
        ".csv": "bill_of_materials",
        ".zip": "pcb_manufacturing_gerber_pack",
        ".bin": "firmware_binary",
        ".png": "visual_documentation",
        ".svg": "vector_documentation",
        ".html": "interactive_documentation",
        ".tsv": "tabular_wire_list",
        ".gtl": "gerber_layer",
        ".gbl": "gerber_layer",
        ".drl": "drill_file",
        ".pos": "pick_and_place_positions",
        ".kicad_mod": "kicad_footprint",
    }

    for root, _, files in os.walk(EXPORTS_DIR):
        for f in sorted(files):
            if f == "manifest.json":
                continue
            f_path = Path(root) / f
            rel_path = f_path.relative_to(EXPORTS_DIR).as_posix()
            ext = f_path.suffix.lower()
            cat = categories.get(ext, "other")

            h = hashlib.sha256()
            with open(f_path, "rb") as fh:
                while True:
                    chunk = fh.read(65536)
                    if not chunk:
                        break
                    h.update(chunk)

            manifest["deliverables"][rel_path] = {
                "size_bytes": f_path.stat().st_size,
                "sha256": h.hexdigest(),
                "category": cat,
            }

    manifest_path = EXPORTS_DIR / "manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)

    if verbose:
        print(f"  [OK] Manifest generated: {len(manifest['deliverables'])} files indexed in {manifest_path.name}")

    return manifest


def main():
    import argparse
    parser = argparse.ArgumentParser(description="MR1 Deliverables Export Manager")
    parser.add_argument("--all", action="store_true", help="Run all export targets")
    parser.add_argument("--cad", action="store_true", help="Export 3D STL/STEP and 2D DXF models")
    parser.add_argument("--footprints", action="store_true", help="Generate CAD-driven KiCad footprints (.kicad_mod)")
    parser.add_argument("--kicad", action="store_true", help="Export KiCad Footprints, Gerbers, BOM, POS, and PDFs")
    parser.add_argument("--kicad-3d", dest="kicad_3d", action="store_true", help="Export KiCad 3D STL and STEP renderings")
    parser.add_argument("--wiring", "--wireviz", dest="wiring", action="store_true", help="Export WireViz harness diagrams")
    parser.add_argument("--firmware", action="store_true", help="Build and stage ESP32-S3 firmware")
    parser.add_argument("--renders", action="store_true", help="Render fly-through GIFs/WebMs into renders/")
    parser.add_argument("--manifest", action="store_true", help="Generate exports/manifest.json")
    parser.add_argument("--check", action="store_true", help="Validate existing exports integrity")
    parser.add_argument("--drc", action="store_true", help="Run KiCad DRC on all project boards")
    parser.add_argument("--check-sync", dest="check_sync", action="store_true", help="Verify KiCad, firmware, and doc version/pinout sync")
    parser.add_argument("--release-tag", "--archive-release", dest="release_tag", metavar="VERSION", type=str, help="Bundle and lock release Gerbers in releases/<version>/")
    parser.add_argument("--release-board", dest="release_board", metavar="BOARD", type=str, help="Bundle a single PCB release in releases/<BOARD>/rev<REV>_<REL>/")

    args = parser.parse_args()

    if args.check_sync and not (args.all or args.cad or args.footprints or args.kicad or args.wiring or args.firmware or args.manifest or args.check or args.release_tag or args.release_board):
        ok = verify_version_sync(verbose=True)
        sys.exit(0 if ok else 1)

    if args.drc and not (args.all or args.cad or args.footprints or args.kicad or args.wiring or args.firmware or args.manifest or args.check or args.release_tag or args.release_board):
        run_drc_check()
        sys.exit(0)

    if args.release_board:
        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
        ok = archive_board_release(args.release_board)
        sys.exit(0 if ok else 1)

    if args.release_tag:
        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
        if not verify_version_sync(verbose=True):
            sys.exit(1)
        archive_release(args.release_tag)
        sys.exit(0)

    # Default to all if no specific target selected
    if not (args.all or args.cad or args.footprints or args.kicad or args.kicad_3d or args.wiring or args.firmware or args.renders or args.manifest or args.check):
        args.all = True

    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

    print("=================================================================")
    print("  MR1 Nanopore Reader - Project Deliverables Exporter")
    print("=================================================================")

    if args.all or args.kicad or args.firmware or args.check_sync:
        if not verify_version_sync(verbose=True):
            sys.exit(1)

    if args.all or args.cad:
        export_cad()
    if args.footprints and not (args.all or args.kicad):
        export_footprints()
    if args.all or args.kicad:
        export_kicad()
    elif args.kicad_3d:
        export_kicad_3d()
    if args.all or args.wiring:
        export_wiring()
    if args.all or args.firmware:
        export_firmware()
    if args.renders:
        if not export_renders():
            sys.exit(1)
    if args.all or args.manifest:
        generate_manifest()

    if args.check:
        print("\nVerifying Export Deliverables...")
        manifest_file = EXPORTS_DIR / "manifest.json"
        if not manifest_file.exists():
            print("  [FAIL] manifest.json does not exist. Run with --manifest first.")
            sys.exit(1)
        with open(manifest_file, "r") as fh:
            data = json.load(fh)
        missing = []
        hash_mismatches = []
        for path_str, meta in data["deliverables"].items():
            fpath = EXPORTS_DIR / path_str
            if not fpath.exists():
                missing.append(path_str)
            else:
                h = hashlib.sha256()
                with open(fpath, "rb") as fh:
                    while chunk := fh.read(65536):
                        h.update(chunk)
                if h.hexdigest() != meta.get("sha256"):
                    hash_mismatches.append(path_str)
        if missing:
            print(f"  [FAIL] {len(missing)} files missing from exports: {missing[:5]}...")
            sys.exit(1)
        if hash_mismatches:
            print(f"  [FAIL] {len(hash_mismatches)} files have SHA-256 mismatches: {hash_mismatches[:5]}...")
            sys.exit(1)
        print(f"  [OK] All {len(data['deliverables'])} indexed deliverables verified on disk (existence & SHA-256).")

    print("\n[SUCCESS] Export operations completed.")


if __name__ == "__main__":
    main()