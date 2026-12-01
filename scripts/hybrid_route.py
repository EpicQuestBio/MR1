#!/usr/bin/env python3
# Created by Lawrence R. Kincheloe III / Molecular Reality Corp (2026).
# Dedicated to the public domain under CC0 1.0 Universal (CC0-1.0).
# SPDX-License-Identifier: CC0-1.0

"""
Hybrid KiCad 10 Auto-Routing Pipeline Orchestrator for MR1 Electronics.
Chains:
  1. OpenAutoRouter (Component island placement, stripping trial routes)
  2. KiCadRoutingTools (Fine-pitch fanout + diff pairs / length-matched buses)
  3. trouting (PathFinder general routing + GND pour stitching + DRC)

Features:
  - Pre-flight toolchain, board stackup, and .kicad_dru validation (--preflight-only)
  - Automated .route_backups/ snapshot management with retention pruning (--keep-backups)
  - Pre-route vs. post-route kicad-cli JSON DRC diffing (--fail-on-drc-regressions)
  - Post-routing copper zone refill + Gerbers, drills, centroid POS, BOM, and ZIP (--export-fab)
  - Direct PCBA header/rotation formatting with per-footprint & regex overrides (--fab-house, --rotation-rules)
"""

import argparse
import csv
import fnmatch
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


def resolve_pcbnew_python(user_python: str | None = None) -> str:
    """Finds the Python interpreter that has KiCad pcbnew bindings available."""
    if user_python:
        return user_python

    # 1. Check current running Python
    try:
        import pcbnew  # noqa: F401
        return sys.executable
    except ImportError:
        pass

    # 2. Check system candidates (e.g., /usr/bin/python3 on Ubuntu where pcbnew is installed)
    candidates = ["/usr/bin/python3", "python3"]
    for c in candidates:
        bin_path = shutil.which(c)
        if bin_path:
            res = subprocess.run(
                [bin_path, "-c", "import pcbnew"],
                capture_output=True,
                text=True,
            )
            if res.returncode == 0:
                return bin_path

    return sys.executable


@dataclass
class PreflightReport:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    info: list[str] = field(default_factory=list)

    def ok(self) -> bool:
        return len(self.errors) == 0

    def print_summary(self) -> None:
        print("\n" + "=" * 68)
        print("PRE-FLIGHT VALIDATION REPORT")
        print("=" * 68)
        for msg in self.info:
            print(f"  [OK]   {msg}")
        for msg in self.warnings:
            print(f"  [WARN] {msg}")
        for msg in self.errors:
            print(f"  [FAIL] {msg}")
        print("=" * 68)
        status = "PASSED" if self.ok() else "FAILED"
        print(f"Result: {status} ({len(self.errors)} errors, {len(self.warnings)} warnings)\n")


def run_preflight(args: argparse.Namespace, pcb_path: Path) -> PreflightReport:
    report = PreflightReport()

    # 1. Check KiCad CLI & pcbnew Python bindings
    kicad_cli = shutil.which("kicad-cli")
    if kicad_cli:
        ver = subprocess.run([kicad_cli, "--version"], capture_output=True, text=True)
        report.info.append(f"kicad-cli found: {ver.stdout.strip()} ({kicad_cli})")
    else:
        report.errors.append("kicad-cli not found in PATH (required for DRC diffing and fab export).")

    # Probe pcbnew in the resolved python binary
    probe_cmd = [
        args.python_bin,
        "-c",
        "import pcbnew; print(pcbnew.GetBuildVersion())",
    ]
    probe_res = subprocess.run(probe_cmd, capture_output=True, text=True)
    if probe_res.returncode == 0:
        report.info.append(f"pcbnew Python bindings loaded via {args.python_bin}: {probe_res.stdout.strip()}")
    else:
        report.errors.append(
            f"Cannot import 'pcbnew' using {args.python_bin}: {probe_res.stderr.strip() or 'ModuleNotFoundError'}"
        )

    # 2. Check Compiler & Rust Acceleration Status
    has_c_compiler = shutil.which("gcc") or shutil.which("clang")
    if has_c_compiler:
        report.info.append(f"C compiler available for trouting core: {has_c_compiler}")
    elif not args.skip_general:
        report.warnings.append("Neither 'gcc' nor 'clang' found; trouting C core compilation may fail.")

    has_cargo = shutil.which("cargo")
    if has_cargo:
        report.info.append(f"Rust compiler ('cargo') available: {has_cargo}")
    elif not args.skip_highspeed:
        report.warnings.append("'cargo' (Rust) not found; KiCadRoutingTools will fall back to slower Python A*.")

    # 3. Check Repository Paths for Active Stages
    stage_dirs = [
        ("OpenAutoRouter", args.oar_dir, not args.skip_place),
        ("KiCadRoutingTools", args.krt_dir, not args.skip_highspeed),
        ("trouting", args.trouting_dir, not args.skip_general),
    ]
    for name, repo_path, is_active in stage_dirs:
        if not is_active:
            continue
        if repo_path and repo_path.is_dir():
            report.info.append(f"{name} repository verified at {repo_path}")
        else:
            msg = (
                f"{name} directory not found at {repo_path}. "
                f"Run `bash scripts/setup_hybrid_router.sh` to install it."
            )
            if args.preflight_only:
                report.warnings.append(msg)
            else:
                report.errors.append(msg)

    # 4. Validate Rotation Rules JSON if supplied
    if args.rotation_rules is not None:
        if not args.rotation_rules.exists():
            report.errors.append(f"--rotation-rules file not found: {args.rotation_rules}")
        else:
            try:
                rules_obj = json.loads(args.rotation_rules.read_text(encoding="utf-8"))
                for section in ("footprint_regex", "value_regex", "designator_regex"):
                    for pat in rules_obj.get(section, {}):
                        re.compile(pat)
                report.info.append(f"Rotation override rules validated: {args.rotation_rules.name}")
            except (json.JSONDecodeError, re.error) as exc:
                report.errors.append(f"Invalid --rotation-rules file ({args.rotation_rules.name}): {exc}")

    # 5. Audit Target .kicad_pcb & Companion Project Files
    if not pcb_path.exists():
        report.errors.append(f"Target board file does not exist: {pcb_path}")
        return report

    pro_path = pcb_path.with_suffix(".kicad_pro")
    if pro_path.exists():
        report.info.append(f"Companion project file found: {pro_path.name}")
    else:
        report.warnings.append(
            f"Missing {pro_path.name}; netclass definitions from .kicad_pro will not be loaded."
        )

    sch_path = pcb_path.with_suffix(".kicad_sch")
    if args.export_fab and not sch_path.exists():
        report.warnings.append(
            f"Missing {sch_path.name}; --export-fab will generate a fallback BOM directly from PCB footprints."
        )

    # Audit PCB using a headless Python script through args.python_bin
    audit_script = f"""
import sys, json, fnmatch
import pcbnew

board = pcbnew.LoadBoard(sys.argv[1])
footprints = list(board.GetFootprints())
nets_by_name = board.GetNetsByName()
all_net_names = [str(k) for k in nets_by_name.keys() if str(k)]
tracks = list(board.GetTracks())
zones = list(board.Zones())

enabled_layers = []
for layer_id in range(pcbnew.PCB_LAYER_ID_COUNT):
    if board.IsLayerEnabled(layer_id):
        enabled_layers.append(board.GetLayerName(layer_id))

positions = [(round(fp.GetPosition().x, 2), round(fp.GetPosition().y, 2)) for fp in footprints]

data = {{
    "footprints_count": len(footprints),
    "all_net_names": all_net_names,
    "tracks_count": len(tracks),
    "zones_count": len(zones),
    "enabled_layers": enabled_layers,
    "unique_positions": len(set(positions)),
}}
print(json.dumps(data))
"""
    try:
        audit_res = subprocess.run(
            [args.python_bin, "-c", audit_script, str(pcb_path)],
            capture_output=True,
            text=True,
        )
        if audit_res.returncode == 0:
            bdata = json.loads(audit_res.stdout)
            all_net_names = bdata["all_net_names"]
            enabled_layers = set(bdata["enabled_layers"])

            report.info.append(
                f"Board loaded: {bdata['footprints_count']} footprints, {len(all_net_names)} nets, "
                f"{bdata['tracks_count']} existing track/via items, {bdata['zones_count']} copper zones."
            )

            for req_layer in args.layers:
                if req_layer not in enabled_layers:
                    report.errors.append(
                        f"Requested layer '{req_layer}' is not enabled in {pcb_path.name} "
                        f"(enabled: {sorted(enabled_layers)})."
                    )

            if args.skip_place and bdata["footprints_count"] > 1 and bdata["unique_positions"] == 1:
                report.warnings.append(
                    "All footprints share identical coordinates (likely unplaced), but --skip-place was set."
                )

            for pattern in args.high_speed_nets:
                matches = [n for n in all_net_names if fnmatch.fnmatch(n, pattern)]
                if not matches:
                    report.warnings.append(f"--high-speed-nets pattern '{pattern}' matched 0 nets on board.")
                else:
                    report.info.append(f"High-speed pattern '{pattern}' matched {len(matches)} net(s).")

            for prefix in args.diff_pairs:
                pos_candidates = [f"{prefix}_P", f"{prefix}+", f"{prefix}_DP", f"{prefix}P"]
                neg_candidates = [f"{prefix}_N", f"{prefix}-", f"{prefix}_DN", f"{prefix}N"]
                has_pos = any(any(n.endswith(p) for p in pos_candidates) for n in all_net_names)
                has_neg = any(any(n.endswith(p) for p in neg_candidates) for n in all_net_names)
                if not (has_pos and has_neg):
                    report.warnings.append(
                        f"--diff-pairs prefix '{prefix}' did not find matching P/N net pair on board."
                    )
                else:
                    report.info.append(f"Differential pair '{prefix}' verified on board.")

            if not args.skip_general and bdata["zones_count"] == 0:
                report.warnings.append(
                    "No copper zones found on board; trouting's GND pour-stitching pass has no zones to fill."
                )
        else:
            report.errors.append(f"Failed to audit {pcb_path.name} via pcbnew: {audit_res.stderr.strip()}")
    except Exception as exc:
        report.errors.append(f"Failed to run board audit subprocess: {exc}")

    # 6. Audit .kicad_dru Custom Design Rules
    dru_path = pcb_path.with_suffix(".kicad_dru")
    if dru_path.exists():
        dru_text = dru_path.read_text(encoding="utf-8")
        rule_names = re.findall(r'\(rule\s+"([^"]+)"', dru_text)
        report.info.append(f"Custom rules file found ({dru_path.name}): {len(rule_names)} rule(s) defined.")

        if "insideArea" in dru_text:
            report.info.append(
                "Detected area-scoped rule ('insideArea'): supported by KiCadRoutingTools; "
                "verified via kicad-cli DRC after trouting."
            )
        if "edge_clearance" in dru_text:
            report.warnings.append(
                "Custom 'edge_clearance' rule found in .kicad_dru; verify board outline keepout after Stage 3."
            )
    else:
        report.info.append("No .kicad_dru file present (using standard netclass rules from .kicad_pro).")

    return report


def manage_backups(pcb_path: Path, keep_count: int) -> Path:
    """
    Saves a timestamped backup inside <board_dir>/.route_backups/ and prunes
    older backups exceeding keep_count.
    """
    backup_dir = pcb_path.parent / ".route_backups"
    backup_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = backup_dir / f"{pcb_path.stem}_{timestamp}.kicad_pcb"
    shutil.copy2(pcb_path, backup_path)
    print(f"[Backup] Saved snapshot to {backup_path}")

    pattern = f"{pcb_path.stem}_*.kicad_pcb"
    existing = sorted(backup_dir.glob(pattern), key=lambda p: p.stat().st_mtime, reverse=True)
    if keep_count > 0 and len(existing) > keep_count:
        for stale in existing[keep_count:]:
            stale.unlink()
            print(f"[Backup] Pruned expired snapshot: {stale.name}")

    return backup_path


def run_kicad_drc(pcb_path: Path, output_json: Path, step_name: str) -> dict:
    """Runs kicad-cli DRC and returns the parsed JSON dictionary."""
    run_cmd(
        [
            "kicad-cli",
            "pcb",
            "drc",
            "--format",
            "json",
            "--severity-all",
            "--output",
            str(output_json),
            str(pcb_path),
        ],
        step_name=step_name,
    )
    if not output_json.exists():
        return {"violations": [], "unconnected_items": []}
    return json.loads(output_json.read_text(encoding="utf-8"))


def _violation_signature(v: dict) -> tuple:
    """Builds a stable signature for a KiCad DRC violation."""
    v_type = v.get("type", "unknown")
    severity = v.get("severity", "error")
    desc = v.get("description", "")
    items = tuple(
        sorted(
            f"{item.get('description', '')}@{round(item.get('pos', {}).get('x', 0), 2)},"
            f"{round(item.get('pos', {}).get('y', 0), 2)}"
            for item in v.get("items", [])
        )
    )
    return (v_type, severity, desc, items)


def diff_drc_reports(pre_data: dict, post_data: dict, max_details: int = 15) -> tuple[int, int]:
    """
    Compares pre-route and post-route kicad-cli JSON DRC reports.
    Returns (new_violations_count, remaining_unconnected_count).
    """
    pre_violations = pre_data.get("violations", [])
    post_violations = post_data.get("violations", [])

    pre_sigs = Counter(_violation_signature(v) for v in pre_violations)
    post_sigs = Counter(_violation_signature(v) for v in post_violations)

    new_sigs = post_sigs - pre_sigs
    resolved_sigs = pre_sigs - post_sigs

    new_count = sum(new_sigs.values())
    resolved_count = sum(resolved_sigs.values())

    pre_unconnected = len(pre_data.get("unconnected_items", []))
    post_unconnected = len(post_data.get("unconnected_items", []))
    unconnected_delta = post_unconnected - pre_unconnected

    print("\n" + "=" * 68)
    print("DRC COMPARISON REPORT (PRE-ROUTE vs. POST-ROUTE)")
    print("=" * 68)
    print(f"  Total DRC Violations : {len(pre_violations)} -> {len(post_violations)} "
          f"(+{new_count} new, -{resolved_count} resolved)")
    print(f"  Unconnected Airwires : {pre_unconnected} -> {post_unconnected} "
          f"({unconnected_delta:+d})")

    if new_count > 0:
        print("\n  New Violations by Category:")
        by_type = Counter()
        for (v_type, severity, _, _), count in new_sigs.items():
            by_type[f"{v_type} ({severity})"] += count
        for label, count in by_type.most_common():
            print(f"    - {label}: {count}")

        print(f"\n  Sample New Violations (up to {max_details}):")
        shown = 0
        for (v_type, severity, desc, items), count in new_sigs.items():
            if shown >= max_details:
                break
            loc = f" [{', '.join(items)}]" if items else ""
            suffix = f" (x{count})" if count > 1 else ""
            print(f"    * [{severity.upper()}] {v_type}: {desc}{loc}{suffix}")
            shown += 1

    if post_unconnected > 0:
        print(f"\n  Remaining Unconnected Nets (up to {max_details}):")
        for item in post_data.get("unconnected_items", [])[:max_details]:
            desc = item.get("description", "Unconnected item")
            ends = [i.get("description", "") for i in item.get("items", [])]
            print(f"    * {desc}: {' <-> '.join(ends)}")

    print("=" * 68 + "\n")
    return new_count, post_unconnected


def refill_copper_zones(pcb_path: Path, python_bin: str) -> int:
    """
    Refills all copper zones on the board using KiCad's native pcbnew.ZONE_FILLER
    and saves the updated board to disk. Returns the number of zones filled.
    """
    fill_script = """
import sys
import pcbnew

board = pcbnew.LoadBoard(sys.argv[1])
zones = board.Zones()
count = len(zones)
if count > 0:
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(zones)
    pcbnew.SaveBoard(sys.argv[1], board)
print(count)
"""
    res = subprocess.run([python_bin, "-c", fill_script, str(pcb_path)], capture_output=True, text=True)
    if res.returncode != 0:
        print(f"[Zone Fill Warning] Failed to fill zones: {res.stderr.strip()}", file=sys.stderr)
        return 0

    count = int(res.stdout.strip() or "0")
    print(f"[Zone Fill] Refilled {count} copper zone(s) and saved {pcb_path.name}.")
    return count


def _export_pcb_fallback_bom(pcb_path: Path, bom_csv_path: Path, python_bin: str) -> None:
    """
    Generates a grouped CSV BOM directly from .kicad_pcb footprints via pcbnew
    when a matching .kicad_sch schematic is unavailable.
    """
    bom_script = f"""
import sys, csv
from collections import defaultdict
import pcbnew

board = pcbnew.LoadBoard(sys.argv[1])
grouped = defaultdict(list)

for fp in board.GetFootprints():
    if hasattr(fp, "IsExcludedFromBOM") and fp.IsExcludedFromBOM():
        continue
    ref = fp.GetReference()
    val = fp.GetValue()
    fpid = str(fp.GetFPID().GetUniStringLibId())
    dnp = bool(fp.IsDNP()) if hasattr(fp, "IsDNP") else False
    fields = fp.GetFieldsText() if hasattr(fp, "GetFieldsText") else {{}}
    mfg = fields.get("Manufacturer", "")
    mpn = fields.get("MPN", "")
    lcsc = fields.get("LCSC", fields.get("LCSC Part #", ""))
    grouped[(val, fpid, mfg, mpn, lcsc, dnp)].append(ref)

with open(sys.argv[2], "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Designator", "Value", "Footprint", "Quantity", "DNP", "Manufacturer", "MPN", "LCSC"])
    for (val, fpid, mfg, mpn, lcsc, dnp), refs in sorted(grouped.items(), key=lambda item: item[1][0]):
        refs_sorted = sorted(refs)
        writer.writerow([", ".join(refs_sorted), val, fpid, len(refs_sorted), "Yes" if dnp else "", mfg, mpn, lcsc])
"""
    subprocess.run([python_bin, "-c", bom_script, str(pcb_path), str(bom_csv_path)], check=True)
    print(f"[Fab Export] Generated board-derived BOM: {bom_csv_path.name}")


def _normalize_rotation(raw_rot: str, offset_deg: float = 0.0) -> str:
    """Wraps rotation angle (degrees) into [0, 360) and formats cleanly."""
    try:
        angle = (float(raw_rot) + offset_deg) % 360.0
        if abs(angle - 360.0) < 1e-6 or abs(angle) < 1e-6:
            angle = 0.0
        return f"{angle:.2f}".rstrip("0").rstrip(".")
    except ValueError:
        return raw_rot


def format_pcba_for_fab_house(
    pos_csv_path: Path,
    bom_csv_path: Path,
    fab_house: str,
    rotation_offset: float = 0.0,
    rotation_rules_path: Path | None = None,
) -> None:
    """
    Rewrites standard KiCad POS and BOM CSV files to match JLCPCB or PCBWay
    PCBA upload requirements when fab_house != 'standard'.
    """
    if fab_house == "standard":
        return

    # Load optional rotation rules JSON
    rules_obj: dict = {}
    if rotation_rules_path and rotation_rules_path.is_file():
        try:
            rules_obj = json.loads(rotation_rules_path.read_text(encoding="utf-8"))
        except Exception:
            pass

    footprint_regexes = [(re.compile(p), offset) for p, offset in rules_obj.get("footprint_regex", {}).items()]
    value_regexes = [(re.compile(p), offset) for p, offset in rules_obj.get("value_regex", {}).items()]

    # 1. Transform Centroid POS CSV
    if pos_csv_path.exists():
        with pos_csv_path.open("r", newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))

        with pos_csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
            for r in rows:
                ref = r.get("Ref", r.get("Designator", ""))
                val = r.get("Val", r.get("Value", ""))
                pkg = r.get("Package", r.get("Footprint", ""))
                pos_x = r.get("PosX", r.get("Mid X", "0")).replace("mm", "").strip()
                pos_y = r.get("PosY", r.get("Mid Y", "0")).replace("mm", "").strip()
                side_raw = r.get("Side", r.get("Layer", "top")).strip().lower()
                rot_raw = r.get("Rot", r.get("Rotation", "0")).strip()

                # Determine rotation offset: Footprint field > Regex rules > CLI default
                comp_offset = rotation_offset
                for pat, off in footprint_regexes:
                    if pat.search(pkg):
                        comp_offset = off
                        break
                for pat, off in value_regexes:
                    if pat.search(val):
                        comp_offset = off
                        break

                if fab_house == "jlcpcb":
                    layer = "Top" if side_raw in ("top", "f.cu") else "Bottom"
                    mid_x = f"{pos_x}mm"
                    mid_y = f"{pos_y}mm"
                else:  # pcbway
                    layer = "T" if side_raw in ("top", "f.cu") else "B"
                    mid_x = f"{pos_x}mm"
                    mid_y = f"{pos_y}mm"

                rot = _normalize_rotation(rot_raw, comp_offset)
                writer.writerow([ref, mid_x, mid_y, layer, rot])

        print(f"[Fab Export] Formatted centroid POS CSV for {fab_house.upper()}: {pos_csv_path.name}")

    # 2. Transform Grouped BOM CSV
    if bom_csv_path.exists():
        with bom_csv_path.open("r", newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))

        with bom_csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if fab_house == "jlcpcb":
                writer.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
                for r in rows:
                    val = r.get("Value", r.get("Comment", ""))
                    des = r.get("Designator", r.get("Reference", ""))
                    fp = r.get("Footprint", "")
                    fp_short = fp.split(":", 1)[-1] if ":" in fp else fp
                    lcsc = r.get("LCSC", r.get("LCSC Part #", ""))
                    writer.writerow([val, des, fp_short, lcsc])
            elif fab_house == "pcbway":
                writer.writerow([
                    "Item #",
                    "Designator",
                    "Qty",
                    "Manufacturer",
                    "MPN",
                    "Value",
                    "Package/Footprint",
                    "Description",
                ])
                for idx, r in enumerate(rows, start=1):
                    des = r.get("Designator", r.get("Reference", ""))
                    qty = r.get("Quantity", r.get("Qty", "1"))
                    mfg = r.get("Manufacturer", "")
                    mpn = r.get("MPN", "")
                    val = r.get("Value", "")
                    fp = r.get("Footprint", "")
                    fp_short = fp.split(":", 1)[-1] if ":" in fp else fp
                    desc = f"{val} ({fp_short})" if fp_short else val
                    writer.writerow([idx, des, qty, mfg, mpn, val, fp_short, desc])

        print(f"[Fab Export] Formatted BOM CSV for {fab_house.upper()}: {bom_csv_path.name}")


def export_fabrication_package(
    pcb_path: Path,
    fab_dir: Path,
    layers: list[str],
    python_bin: str,
    fab_house: str = "standard",
    rotation_offset: float = 0.0,
    rotation_rules_path: Path | None = None,
) -> Path:
    """
    Exports Protel-extended Gerbers, Excellon drill files, centroid POS CSV,
    grouped BOM CSV, and a fabrication/PCBA ZIP archive via kicad-cli.
    """
    if fab_dir.exists():
        shutil.rmtree(fab_dir)
    fab_dir.mkdir(parents=True, exist_ok=True)

    # 1. Export Gerbers with Protel extensions
    fab_layers = [
        *layers,
        "F.Paste",
        "B.Paste",
        "F.Silkscreen",
        "B.Silkscreen",
        "F.Mask",
        "B.Mask",
        "Edge.Cuts",
    ]
    unique_layers = list(dict.fromkeys(fab_layers))

    run_cmd(
        [
            "kicad-cli",
            "pcb",
            "export",
            "gerbers",
            "--output",
            f"{fab_dir}/",
            "--layers",
            ",".join(unique_layers),
            "--use-protel-extensions",
            "--subtract-soldermask",
            str(pcb_path),
        ],
        step_name="Fab Export 1/4: Gerber Layers",
    )

    # 2. Export Excellon Drill Files + Drill Map
    run_cmd(
        [
            "kicad-cli",
            "pcb",
            "export",
            "drill",
            "--output",
            f"{fab_dir}/",
            "--format",
            "excellon",
            "--excellon-units",
            "mm",
            "--generate-map",
            "--map-format",
            "pdf",
            str(pcb_path),
        ],
        step_name="Fab Export 2/4: Excellon Drill Files",
    )

    # 3. Export Component Placement / Centroid File (POS/CPL)
    pos_csv_path = fab_dir / f"{pcb_path.stem}_pos.csv"
    run_cmd(
        [
            "kicad-cli",
            "pcb",
            "export",
            "pos",
            "--output",
            str(pos_csv_path),
            "--format",
            "csv",
            "--units",
            "mm",
            "--side",
            "both",
            "--use-drill-file-origin",
            "--exclude-dnp",
            str(pcb_path),
        ],
        step_name="Fab Export 3/4: Centroid Placement (POS/CPL)",
    )

    # 4. Export Grouped Bill of Materials (BOM)
    bom_csv_path = fab_dir / f"{pcb_path.stem}_bom.csv"
    sch_path = pcb_path.with_suffix(".kicad_sch")
    if sch_path.exists():
        run_cmd(
            [
                "kicad-cli",
                "sch",
                "export",
                "bom",
                "--output",
                str(bom_csv_path),
                "--fields",
                "Reference,Value,Footprint,${QUANTITY},${DNP},Manufacturer,MPN,LCSC",
                "--labels",
                "Designator,Value,Footprint,Quantity,DNP,Manufacturer,MPN,LCSC",
                "--group-by",
                "Value,Footprint,${DNP}",
                "--exclude-dnp",
                str(sch_path),
            ],
            step_name="Fab Export 4/4: Schematic Bill of Materials (BOM)",
        )
    else:
        print("\n[Fab Export 4/4: Bill of Materials] No .kicad_sch found; falling back to PCB footprints.")
        _export_pcb_fallback_bom(pcb_path, bom_csv_path, python_bin)

    # 5. Remap BOM & POS Headers/Rotations for Target Fab House
    format_pcba_for_fab_house(pos_csv_path, bom_csv_path, fab_house, rotation_offset, rotation_rules_path)

    # 6. Package into Timestamped Fabrication & Assembly ZIP
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    suffix = f"_{fab_house}" if fab_house != "standard" else ""
    zip_path = fab_dir.parent / f"{pcb_path.stem}_fab{suffix}_{timestamp}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in sorted(fab_dir.iterdir()):
            if file_path.is_file():
                zf.write(file_path, arcname=file_path.name)

    print(f"[Fab Export] Created fabrication & assembly archive: {zip_path}")
    return zip_path


def run_cmd(cmd: list[str], cwd: Path | None = None, step_name: str = "") -> None:
    print(f"\n[{step_name}] Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=cwd, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"[{step_name}] Failed with exit code {result.returncode}")


def strip_copper_tracks_and_vias(pcb_path: Path) -> None:
    """
    Removes (segment ...), (arc ...), and (via ...) top-level S-expressions
    after OpenAutoRouter finishes placement so Stage 2 starts with clean copper.
    """
    text = pcb_path.read_text(encoding="utf-8")
    out = []
    i = 0
    n = len(text)
    targets = ("(segment", "(arc", "(via")

    while i < n:
        matched = next((t for t in targets if text.startswith(t, i) and text[i + len(t)].isspace()), None)
        if matched:
            depth = 0
            while i < n:
                if text[i] == "(":
                    depth += 1
                elif text[i] == ")":
                    depth -= 1
                    if depth == 0:
                        i += 1
                        break
                i += 1
        else:
            out.append(text[i])
            i += 1

    pcb_path.write_text("".join(out), encoding="utf-8")
    print("[Stage 1 Cleanup] Stripped trial routes; retained component placement.")


def lock_existing_copper(pcb_path: Path) -> None:
    """
    Marks all existing segments, arcs, and vias as `(locked yes)` in KiCad S-expression
    format so downstream routers treat Stage 2 routes as fixed obstacles.
    """
    text = pcb_path.read_text(encoding="utf-8")

    def add_lock(match: re.Match) -> str:
        block = match.group(0)
        if "(locked yes)" in block:
            return block
        return block[:-1] + " (locked yes))"

    pattern = re.compile(r"\((?:segment|arc|via)\b[^()]*?(?:\([^()]*\)[^()]*?)*\)")
    updated = pattern.sub(add_lock, text)
    pcb_path.write_text(updated, encoding="utf-8")
    print("[Stage 2 Lock] Locked all high-speed/fanout tracks and vias.")


def apply_curved_eyelet_via_teardrops(
    pcb_path: Path,
    oar_dir: Path,
    python_bin: str,
    cu_layers: list[str],
) -> int:
    """
    Enables curved & eyelet teardrop connections on all vias:
      1. Updates companion .kicad_pro teardrop_options and teardrop_parameters
         (td_enabled=true, td_curve_segcount=6, td_height_ratio=1.0, td_onvia=true).
      2. Sets native KiCad 10 curved/eyelet teardrop parameters on every PCB_VIA.
      3. Synthesizes DRC-clean curved via teardrop copper fillets via OpenAutoRouter's
         postprocessing/teardrop.py when available.
    """
    import tempfile

    pro_path = pcb_path.with_suffix(".kicad_pro")
    if pro_path.exists():
        pro_data = json.loads(pro_path.read_text(encoding="utf-8"))
        ds = pro_data.setdefault("board", {}).setdefault("design_settings", {})
        for opt in ds.get("teardrop_options", []):
            opt["td_onvia"] = True
        for param in ds.get("teardrop_parameters", []):
            param["td_enabled"] = True
            param["td_curve_segcount"] = 6
            param["td_height_ratio"] = 1.0
            param["td_length_ratio"] = 0.5
            param["td_allow_use_two_tracks"] = True
            param["td_on_pad_in_zone"] = True
        pro_path.write_text(json.dumps(pro_data, indent=2) + "\n", encoding="utf-8")
        print(f"[Teardrops] Enabled curved eyelet teardrops in {pro_path.name}")

    layer_map = {"F.Cu": "F", "B.Cu": "B", "In1.Cu": "In1", "In2.Cu": "In2"}
    oar_layers = {layer_map.get(l, l) for l in cu_layers}

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        board_json = tmp / "board.json"
        routes_json = tmp / "routes.json"
        td_json = tmp / "teardrops.json"

        export_board_py = oar_dir / "kicad" / "export_board.py"
        routes_export_py = oar_dir / "kicad" / "routes_export.py"
        teardrop_py = oar_dir / "postprocessing" / "teardrop.py"

        has_oar_td = export_board_py.exists() and routes_export_py.exists() and teardrop_py.exists()
        via_td_count = 0

        if has_oar_td:
            run_cmd([python_bin, str(export_board_py), str(pcb_path), str(board_json)], step_name="Teardrop Board Export")
            run_cmd([python_bin, str(routes_export_py), str(pcb_path), str(routes_json)], step_name="Teardrop Routes Export")

            gen_code = (
                "import json, sys; "
                f"sys.path.insert(0, {str(oar_dir)!r}); "
                "from postprocessing.teardrop import teardrop; "
                f"D = json.load(open({str(board_json)!r})); "
                f"R = json.load(open({str(routes_json)!r})); "
                "vias = R.get('vias', []); "
                "via_d = max((v.get('size', 0.7) for v in vias), default=0.7); "
                f"td = [z for z in teardrop(D, R, via_d=via_d, cu_layers={oar_layers!r}) if z.get('category') == 'via']; "
                f"json.dump(td, open({str(td_json)!r}, 'w')); "
                "print(len(td))"
            )
            res = subprocess.run([sys.executable, "-c", gen_code], capture_output=True, text=True)
            if res.returncode != 0:
                print(f"[Teardrops] Warning: OpenAutoRouter teardrop pass failed: {res.stderr.strip()}", file=sys.stderr)
                has_oar_td = False
            else:
                via_td_count = int(res.stdout.strip().splitlines()[-1])

        apply_code = (
            "import json, pcbnew; "
            f"b = pcbnew.LoadBoard({str(pcb_path)!r}); "
            "via_cnt = 0; "
            "\nfor t in b.GetTracks():\n"
            "    if t.GetClass() == 'PCB_VIA':\n"
            "        t.SetTeardropsEnabled(True)\n"
            "        t.SetTeardropCurved(True)\n"
            "        t.SetTeardropAllowSpanTwoTracks(True)\n"
            "        t.SetTeardropBestWidthRatio(1.0)\n"
            "        t.SetTeardropBestLengthRatio(0.5)\n"
            "        t.SetTeardropPreferZoneConnections(True)\n"
            "        via_cnt += 1\n"
            "cu_set = {pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu}\n"
            "to_remove = [d for d in b.GetDrawings() if d.GetClass() == 'PCB_SHAPE' and d.GetShape() == pcbnew.SHAPE_T_POLY and d.GetLayer() in cu_set]\n"
            "for d in to_remove:\n"
            "    b.Remove(d)\n"
            f"td_path = {str(td_json)!r}\n"
            "added = 0\n"
            f"if {has_oar_td!r}:\n"
            "    td = json.load(open(td_path))\n"
            "    LAY = {'F': pcbnew.F_Cu, 'B': pcbnew.B_Cu, 'In1': pcbnew.In1_Cu, 'In2': pcbnew.In2_Cu}\n"
            "    MM = pcbnew.FromMM\n"
            "    nets = {n.GetNetname(): n for n in b.GetNetsByName().values()}\n"
            "    for z in td:\n"
            "        if z['layer'] not in LAY or z['net'] not in nets:\n"
            "            continue\n"
            "        fo = pcbnew.PCB_SHAPE(b)\n"
            "        fo.SetShape(pcbnew.SHAPE_T_POLY)\n"
            "        ps = pcbnew.SHAPE_POLY_SET()\n"
            "        ps.NewOutline()\n"
            "        for x, y in z['pts']:\n"
            "            ps.Append(MM(x), MM(y))\n"
            "        fo.SetPolyShape(ps)\n"
            "        fo.SetFilled(True)\n"
            "        fo.SetWidth(0)\n"
            "        fo.SetLayer(LAY[z['layer']])\n"
            "        fo.SetNet(nets[z['net']])\n"
            "        b.Add(fo)\n"
            "        added += 1\n"
            f"b.Save({str(pcb_path)!r})\n"
            "print(f'vias={via_cnt} shapes={added}')\n"
        )
        run_cmd([python_bin, "-c", apply_code], step_name="Apply Curved & Eyelet Via Teardrops")
        return via_td_count


def main() -> int:
    parser = argparse.ArgumentParser(description="Hybrid KiCad Auto-Routing Pipeline Orchestrator (MR1)")
    parser.add_argument("pcb", type=Path, help="Path to target .kicad_pcb file")

    # Pre-flight & post-flight controls
    parser.add_argument("--preflight-only", action="store_true",
                        help="Run toolchain, board, and .kicad_dru validation checks and exit")
    parser.add_argument("--strict-preflight", action="store_true",
                        help="Abort execution if pre-flight raises any warnings as well as errors")
    parser.add_argument("--fail-on-drc-regressions", action="store_true",
                        help="Exit with code 1 if post-route DRC introduces new violations")
    parser.add_argument("--keep-backups", type=int, default=5,
                        help="Number of timestamped backups to retain in .route_backups/ (default: 5)")

    # Manufacturing export controls
    parser.add_argument("--export-fab", action="store_true",
                        help="Refill copper zones and generate Gerbers, drills, POS, BOM, and fab ZIP on clean DRC")
    parser.add_argument("--fab-house", choices=["standard", "jlcpcb", "pcbway"], default="standard",
                        help="Format BOM and centroid POS CSV headers/units for target PCBA house (default: standard)")
    parser.add_argument("--rotation-offset", type=float, default=0.0,
                        help="Global rotation offset in degrees applied to centroid POS output (default: 0.0)")
    parser.add_argument("--rotation-rules", type=Path, default=None,
                        help="Path to JSON file with footprint/value regex rotation offset mappings")
    parser.add_argument("--fab-dir", type=Path, default=None,
                        help="Output directory for fab/assembly files (default: <board_dir>/fabrication)")
    parser.add_argument("--allow-unconnected-export", action="store_true",
                        help="Allow --export-fab even if unconnected airwires remain (still requires 0 DRC regressions)")

    # Pipeline toggles
    parser.add_argument("--skip-place", action="store_true", help="Skip Stage 1 (OpenAutoRouter placement)")
    parser.add_argument("--skip-highspeed", action="store_true", help="Skip Stage 2 (KiCadRoutingTools)")
    parser.add_argument("--skip-general", action="store_true", help="Skip Stage 3 (trouting)")
    parser.add_argument("--keep-tracks", action="store_true",
                        help="Preserve existing tracks and vias during trouting (--keep-tracks)")
    parser.add_argument("--via-teardrops", action="store_true",
                        help="Enable curved & eyelet teardrop connections on all vias")

    # Tool locations
    default_tools_base = Path(
        os.environ.get("KICAD_HYBRID_ROUTER_DIR", os.path.expanduser("~/.local/share/kicad-hybrid-router"))
    )
    if not default_tools_base.exists() and (Path.home() / "tools" / "kicad-hybrid-router").exists():
        default_tools_base = Path.home() / "tools" / "kicad-hybrid-router"

    parser.add_argument("--oar-dir", type=Path, default=default_tools_base / "OpenAutoRouter",
                        help="Path to OpenAutoRouter repository")
    parser.add_argument("--krt-dir", type=Path, default=default_tools_base / "KiCadRoutingTools",
                        help="Path to KiCadRoutingTools repository")
    parser.add_argument("--trouting-dir", type=Path, default=default_tools_base / "trouting",
                        help="Path to trouting repository")
    parser.add_argument("--python-bin", default=None,
                        help="Python executable with pcbnew bindings (default: auto-detected)")

    # Stage 2 (KiCadRoutingTools) parameters
    parser.add_argument("--fanout-bga", action="store_true", help="Run BGA escape fanout before routing")
    parser.add_argument("--fanout-qfn", action="store_true", help="Run QFN/QFP pad fanout before routing")
    parser.add_argument("--high-speed-nets", nargs="*", default=[],
                        help="Net names or wildcards for KiCadRoutingTools (e.g., 'USB_*' 'DDR_*' 'CLK')")
    parser.add_argument("--diff-pairs", nargs="*", default=[],
                        help="Differential pair prefixes for KiCadRoutingTools (e.g., 'HOST_D' 'USB_MCU_D')")
    parser.add_argument("--layers", nargs="+", default=["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"],
                        help="Copper routing layers (e.g., F.Cu In1.Cu In2.Cu B.Cu)")

    args = parser.parse_args()
    args.python_bin = resolve_pcbnew_python(args.python_bin)
    pcb_path: Path = args.pcb.resolve()

    # Run Pre-Flight Validation
    report = run_preflight(args, pcb_path)
    report.print_summary()

    if args.preflight_only:
        if not report.ok() or (args.strict_preflight and report.warnings):
            return 1
        return 0

    if not report.ok():
        print("Aborting routing pipeline due to pre-flight errors.", file=sys.stderr)
        return 1
    if args.strict_preflight and report.warnings:
        print("Aborting routing pipeline due to pre-flight warnings (--strict-preflight).", file=sys.stderr)
        return 1

    # 0a. Managed Timestamped Backup
    manage_backups(pcb_path, keep_count=args.keep_backups)

    # 0b. Pre-Route Baseline DRC Snapshot
    drc_dir = pcb_path.parent / ".route_backups"
    pre_drc_path = drc_dir / f"{pcb_path.stem}_drc_pre.json"
    post_drc_path = pcb_path.with_name(f"{pcb_path.stem}_drc.json")
    pre_drc_data = run_kicad_drc(pcb_path, pre_drc_path, step_name="Stage 0: Pre-Route DRC Baseline")

    # ---------------------------------------------------------
    # STAGE 1: OpenAutoRouter (Component Island Placement)
    # ---------------------------------------------------------
    if not args.skip_place:
        oar_out = pcb_path.with_name(f"{pcb_path.stem}_placed.kicad_pcb")
        run_cmd(
            [
                args.python_bin,
                str(args.oar_dir / "route.py"),
                str(pcb_path),
                "-o",
                str(oar_out),
                "--place-only",
            ],
            cwd=args.oar_dir,
            step_name="Stage 1: OpenAutoRouter Placement",
        )
        if oar_out.exists():
            shutil.move(str(oar_out), str(pcb_path))
        strip_copper_tracks_and_vias(pcb_path)

    # ---------------------------------------------------------
    # STAGE 2: KiCadRoutingTools (Fanout & High-Speed Buses)
    # ---------------------------------------------------------
    if not args.skip_highspeed:
        if args.fanout_bga:
            run_cmd(
                [
                    args.python_bin,
                    str(args.krt_dir / "bga_fanout.py"),
                    str(pcb_path),
                    str(pcb_path),
                ],
                cwd=args.krt_dir,
                step_name="Stage 2a: BGA Fanout",
            )

        if args.fanout_qfn:
            run_cmd(
                [
                    args.python_bin,
                    str(args.krt_dir / "qfn_fanout.py"),
                    str(pcb_path),
                    str(pcb_path),
                ],
                cwd=args.krt_dir,
                step_name="Stage 2b: QFN/QFP Fanout",
            )

        if args.high_speed_nets or args.diff_pairs:
            krt_cmd = [
                args.python_bin,
                str(args.krt_dir / "route.py"),
                str(pcb_path),
                str(pcb_path),
                "--layers",
                *args.layers,
            ]
            if args.high_speed_nets:
                krt_cmd.extend(["--nets", *args.high_speed_nets])
            if args.diff_pairs:
                krt_cmd.extend(["--diff-pairs", *args.diff_pairs])

            run_cmd(krt_cmd, cwd=args.krt_dir, step_name="Stage 2c: KiCadRoutingTools High-Speed")

        lock_existing_copper(pcb_path)

    # ---------------------------------------------------------
    # STAGE 3: trouting (PathFinder General Routing & GND Pour)
    # ---------------------------------------------------------
    if not args.skip_general:
        trouting_cmd = [
            args.python_bin,
            str(args.trouting_dir / "trouting.py"),
            str(pcb_path),
        ]
        if args.keep_tracks:
            trouting_cmd.append("--keep-tracks")
        run_cmd(
            trouting_cmd,
            cwd=args.trouting_dir,
            step_name="Stage 3: trouting PathFinder & Pour Stitching",
        )

    # ---------------------------------------------------------
    # STAGE 3.5: Curved & Eyelet Via Teardrops
    # ---------------------------------------------------------
    if args.via_teardrops:
        apply_curved_eyelet_via_teardrops(pcb_path, args.oar_dir, args.python_bin, args.layers)

    # ---------------------------------------------------------
    # STAGE 4: Zone Refill & Post-Route DRC Verification
    # ---------------------------------------------------------
    if args.export_fab or args.via_teardrops:
        refill_copper_zones(pcb_path, args.python_bin)

    post_drc_data = run_kicad_drc(pcb_path, post_drc_path, step_name="Final DRC Verification")
    new_regressions, remaining_unconnected = diff_drc_reports(pre_drc_data, post_drc_data)

    print(f"[Done] Post-route DRC report written to: {post_drc_path}")
    if args.fail_on_drc_regressions and new_regressions > 0:
        print(
            f"Exiting with error: {new_regressions} new DRC regression(s) introduced (--fail-on-drc-regressions).",
            file=sys.stderr,
        )
        return 1

    # ---------------------------------------------------------
    # STAGE 5: Manufacturing & Assembly Export
    # ---------------------------------------------------------
    if args.export_fab:
        if new_regressions > 0:
            print(
                f"[Fab Export] Skipped: {new_regressions} new DRC violation(s) must be resolved before exporting.",
                file=sys.stderr,
            )
            return 1
        if remaining_unconnected > 0 and not args.allow_unconnected_export:
            print(
                f"[Fab Export] Skipped: {remaining_unconnected} unconnected airwire(s) remain "
                "(pass --allow-unconnected-export to override).",
                file=sys.stderr,
            )
            return 1

        fab_out_dir = args.fab_dir.resolve() if args.fab_dir else (pcb_path.parent / "fabrication")
        export_fabrication_package(
            pcb_path,
            fab_out_dir,
            args.layers,
            python_bin=args.python_bin,
            fab_house=args.fab_house,
            rotation_offset=args.rotation_offset,
            rotation_rules_path=args.rotation_rules,
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
