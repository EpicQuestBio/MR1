#!/usr/bin/env python3
# Created by Lawrence R. Kincheloe III / Molecular Reality Corp (2026).
# Dedicated to the public domain under CC0 1.0 Universal (CC0-1.0).
# SPDX-License-Identifier: CC0-1.0

"""
Synchronize hardware_versions.json across KiCad PCBs, schematics, project
variables, silkscreen ${REVISION} markings, and firmware headers.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import uuid
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
VERSIONS_FILE = REPO_ROOT / "hardware_versions.json"

SILK_PLACEMENTS = {
    "MR1": {"label": "MR1 REV ${REVISION}", "x": 73.6, "y": 42.5, "uuid": "a1b2c3d4-0001-4000-8000-000000000001"},
    "Amplifier": {"label": "AMP REV ${REVISION}", "x": 43.7, "y": 65.0, "uuid": "a1b2c3d4-0002-4000-8000-000000000002"},
    "Interposer": {"label": "INT REV ${REVISION}", "x": 43.7, "y": 63.0, "uuid": "a1b2c3d4-0003-4000-8000-000000000003"},
    "Pump": {"label": "PUMP REV ${REVISION}", "x": 100.0, "y": 58.0, "uuid": "a1b2c3d4-0004-4000-8000-000000000004"},
}


def load_versions() -> dict:
    return json.loads(VERSIONS_FILE.read_text(encoding="utf-8"))


def _upsert_title_block(text: str, title: str, rev: str, release_ver: str) -> str:
    tb_block = (
        f'\t(title_block\n'
        f'\t\t(title "{title}")\n'
        f'\t\t(rev "{rev}")\n'
        f'\t\t(company "Molecular Reality Corp")\n'
        f'\t\t(comment 1 "Release: {release_ver}")\n'
        f'\t)'
    )
    m = re.search(r'\n\t\(title_block\n.*?\n\t\)', text, re.S)
    if m:
        body = m.group(0)
        if re.search(r'\(rev\s+"[^"]*"\)', body):
            new_body = re.sub(r'\(rev\s+"[^"]*"\)', f'(rev "{rev}")', body)
        else:
            new_body = body.replace('(title_block\n', f'(title_block\n\t\t(rev "{rev}")\n', 1)
        return text[:m.start()] + new_body + text[m.end():]

    # Insert after (paper "...")
    paper_m = re.search(r'(\n\t\(paper\s+"[^"]+"\))', text)
    if paper_m:
        idx = paper_m.end()
        return text[:idx] + "\n" + tb_block + text[idx:]
    raise RuntimeError("Could not locate (paper ...) to insert (title_block ...)")


def _upsert_silkscreen_rev(text: str, board: str) -> str:
    cfg = SILK_PLACEMENTS[board]
    label = cfg["label"]
    if label in text:
        return text
    gr_text = (
        f'\t(gr_text "{label}"\n'
        f'\t\t(at {cfg["x"]} {cfg["y"]} 0)\n'
        f'\t\t(layer "F.SilkS")\n'
        f'\t\t(uuid "{cfg["uuid"]}")\n'
        f'\t\t(effects\n'
        f'\t\t\t(font\n'
        f'\t\t\t\t(size 1.0 1.0)\n'
        f'\t\t\t\t(thickness 0.15)\n'
        f'\t\t\t)\n'
        f'\t\t)\n'
        f'\t)\n'
    )
    # Insert right before final closing paren of kicad_pcb
    idx = text.rfind("\n)")
    if idx == -1:
        idx = text.rfind(")")
    return text[:idx] + "\n" + gr_text + text[idx:]


def sync_all(verbose: bool = True) -> int:
    data = load_versions()
    for board, meta in data["boards"].items():
        rev = meta["pcb_rev"]
        rel = meta["release_version"]
        title = meta["title"]
        tag = meta["git_tag"]

        pcb_path = REPO_ROOT / meta["pcb"]
        sch_path = REPO_ROOT / meta["sch"]
        pro_path = REPO_ROOT / meta["pro"]

        # 1. Update PCB title_block + ${REVISION} silkscreen
        pcb_txt = pcb_path.read_text(encoding="utf-8")
        pcb_txt = _upsert_title_block(pcb_txt, title, rev, rel)
        pcb_txt = _upsert_silkscreen_rev(pcb_txt, board)
        pcb_path.write_text(pcb_txt, encoding="utf-8")

        # 2. Update root schematic title_block
        sch_txt = sch_path.read_text(encoding="utf-8")
        sch_txt = _upsert_title_block(sch_txt, title, rev, rel)
        sch_path.write_text(sch_txt, encoding="utf-8")

        # 3. Update .kicad_pro text_variables
        pro_data = json.loads(pro_path.read_text(encoding="utf-8"))
        tv = pro_data.setdefault("text_variables", {})
        tv["BOARD_REV"] = rev
        tv["HW_RELEASE"] = rel
        tv["GIT_TAG"] = tag
        pro_path.write_text(json.dumps(pro_data, indent=2) + "\n", encoding="utf-8")

        if verbose:
            print(f"[SYNC] {board:<12} rev={rev:<5} release={rel:<10} -> PCB, SCH, PRO updated")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync hardware_versions.json to KiCad files")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args()
    return sync_all(verbose=not args.quiet)


if __name__ == "__main__":
    sys.exit(main())
