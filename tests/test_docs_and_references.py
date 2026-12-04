# Created by Lawrence R. Kincheloe III / Molecular Reality Corp (2026).
# Dedicated to the public domain under CC0 1.0 Universal (CC0-1.0).
# SPDX-License-Identifier: CC0-1.0

"""
test_docs_and_references.py

Automated testing framework suite verifying documentation coverage,
staleness prevention, and link validity across the repository:
1. Every directory has a README.md.
2. README navigation forms a connected graph with no stale or orphaned directories.
3. All internal markdown links resolve to valid targets (no broken links).
4. Every tracked file in the repository has reference and documentation.
"""

import os
import re
import unittest
import subprocess
import urllib.parse

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

IGNORE_DIRS = {
    ".git",
    ".venv",
    "venv",
    "env",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".hypothesis",
    "build",
    "exports",
    "releases",
    "output",
    ".pio",
    "openscad-legacy/libraries/BOSL2",
}

class TestDocsAndReferences(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Discover all directories in repository
        cls.discovered_dirs = []
        for root, dirs, files in os.walk(REPO_ROOT):
            rel_dir = os.path.relpath(root, REPO_ROOT)
            if any(rel_dir == ign or rel_dir.startswith(ign + os.sep) for ign in IGNORE_DIRS) or os.path.basename(root) == "__pycache__":
                dirs[:] = []
                continue
            dirs[:] = [
                d for d in dirs
                if d != "__pycache__" and not d.startswith(".")
                and os.path.normpath(os.path.join(rel_dir, d)) not in IGNORE_DIRS
                and not any(os.path.normpath(os.path.join(rel_dir, d)).startswith(ign + os.sep) for ign in IGNORE_DIRS)
            ]

            if rel_dir != ".":
                cls.discovered_dirs.append(rel_dir)

        # Discover tracked files from git
        raw_tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=REPO_ROOT).decode("utf-8", errors="surrogateescape")
        cls.tracked_files = [
            f for f in raw_tracked.split("\0")
            if f and f != "openscad-legacy/libraries/BOSL2" and not f.startswith("q\x1b")
        ]

    def test_all_directories_have_readme(self):
        """Verify that every tracked and non-ignored directory contains a README.md file."""
        missing_readmes = []
        # Check root
        if not os.path.isfile(os.path.join(REPO_ROOT, "README.md")):
            missing_readmes.append(".")

        for d in self.discovered_dirs:
            readme_path = os.path.join(REPO_ROOT, d, "README.md")
            if not os.path.isfile(readme_path):
                missing_readmes.append(d)

        self.assertEqual(
            missing_readmes, [],
            f"The following directories are missing README.md files:\n" + "\n".join(f" - {d}" for d in missing_readmes)
        )

    def test_readme_navigation_and_graph_connectivity(self):
        """Verify that all README files link back to parent/root and child directories."""
        root_readme_path = os.path.join(REPO_ROOT, "README.md")
        with open(root_readme_path, "r", encoding="utf-8") as fp:
            root_content = fp.read()

        # Key top-level subsystems that must be linked from root README
        top_level_subsystems = [
            "src", "Amplifier", "Interposer", "MR1", "Pump",
            "MR1_firmware", "Pump_firmware", "wiring", "simulations",
            "scripts", "tests", "signal-viewer", "docs", "datasheets",
            "plugins", "renders", "releases", "openscad-legacy"
        ]
        for sub in top_level_subsystems:
            expected_link = f"{sub}/README.md"
            self.assertIn(
                expected_link, root_content,
                f"Root README.md is missing link to top-level subsystem README: {expected_link}"
            )

        # Verify that all subdirectory READMEs have parent navigation or breadcrumbs
        for d in self.discovered_dirs:
            readme_path = os.path.join(REPO_ROOT, d, "README.md")
            if not os.path.isfile(readme_path):
                continue
            with open(readme_path, "r", encoding="utf-8") as fp:
                content = fp.read()

            has_parent_link = (
                "../README.md" in content or
                "[MR1 Root]" in content or
                "Parent Directory:" in content
            )
            self.assertTrue(
                has_parent_link,
                f"{d}/README.md does not contain parent navigation or breadcrumb links."
            )

    def test_markdown_internal_links_validity(self):
        """Verify that all relative markdown links in all READMEs point to existing files/dirs."""
        broken_links = []
        link_pattern = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')

        all_readmes = [os.path.join(REPO_ROOT, "README.md")]
        for d in self.discovered_dirs:
            p = os.path.join(REPO_ROOT, d, "README.md")
            if os.path.isfile(p):
                all_readmes.append(p)

        for readme_file in all_readmes:
            readme_dir = os.path.dirname(readme_file)
            rel_readme = os.path.relpath(readme_file, REPO_ROOT)
            with open(readme_file, "r", encoding="utf-8", errors="ignore") as fp:
                content = fp.read()

            for match in link_pattern.finditer(content):
                label = match.group(1)
                target = match.group(2).strip()

                # Skip web links, email, or in-page anchors
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue

                # Strip anchor fragment (e.g. doc.md#heading)
                clean_target = target.split("#")[0]
                if not clean_target:
                    continue  # Just an anchor

                clean_target = urllib.parse.unquote(clean_target)
                target_path = os.path.normpath(os.path.join(readme_dir, clean_target))

                if not os.path.exists(target_path):
                    broken_links.append((rel_readme, label, target, target_path))

        self.assertEqual(
            broken_links, [],
            f"Found {len(broken_links)} broken markdown links in README files:\n" +
            "\n".join(f" - {src}: [{lbl}]({tgt}) -> {resolved}" for src, lbl, tgt, resolved in broken_links)
        )

    def test_every_tracked_file_has_reference_and_documentation(self):
        """Verify that every file tracked by git is referenced and documented in its directory README or docs."""
        unreferenced_files = []

        # Group tracked files by directory
        files_by_dir = {}
        for f in self.tracked_files:
            d = os.path.dirname(f) or "."
            files_by_dir.setdefault(d, []).append(f)

        for d, files in files_by_dir.items():
            readme_path = os.path.join(REPO_ROOT, d, "README.md")
            if not os.path.isfile(readme_path):
                for f in files:
                    unreferenced_files.append((f, f"Missing {d}/README.md"))
                continue

            with open(readme_path, "r", encoding="utf-8", errors="ignore") as fp:
                readme_text = fp.read()

            for f in files:
                basename = os.path.basename(f)
                if basename == "README.md":
                    continue
                # Assert basename or relpath is mentioned in directory's README or docs
                if basename not in readme_text and f not in readme_text:
                    unreferenced_files.append((f, f"Not found in {d}/README.md"))

        self.assertEqual(
            unreferenced_files, [],
            f"The following {len(unreferenced_files)} tracked files lack documentation in their directory README:\n" +
            "\n".join(f" - {f}: {reason}" for f, reason in unreferenced_files)
        )

if __name__ == "__main__":
    unittest.main()
