#!/usr/bin/env python3
"""Self-contained CI test suite for this standalone Agent Skill repository."""

from __future__ import annotations

import ast
import re
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent
KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
ABS_PATH_RE = re.compile(r"(?:/Users/[A-Za-z0-9._-]+/|/home/[A-Za-z0-9._-]+/|C:\\Users\\[A-Za-z0-9._-]+\\)")


class TestSkillStructure(unittest.TestCase):
    def test_frontmatter_and_line_budget(self) -> None:
        raw = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        lines = raw.splitlines()
        self.assertTrue(raw.startswith("---\n"))
        self.assertLessEqual(len(lines), 220)
        end = lines.index("---", 1)
        fm = "\n".join(lines[1:end])
        m = re.search(r"^name:\s*([a-z0-9-]+)\s*$", fm, re.MULTILINE)
        self.assertIsNotNone(m, "Missing kebab-case name in frontmatter")
        self.assertEqual(m.group(1), ROOT.name)
        self.assertIn("description:", fm)

    def test_relative_links_and_references_coverage(self) -> None:
        skill_raw = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        linked: set[Path] = set()
        for md in sorted(ROOT.rglob("*.md")):
            text = re.sub(r"```[\s\S]*?```", "", md.read_text(encoding="utf-8"))
            self.assertIsNone(ABS_PATH_RE.search(text), f"Personal path in {md}")
            for target in LINK_RE.findall(text):
                t = target.strip().split("#", 1)[0].split("?", 1)[0]
                if not t or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", t):
                    continue
                resolved = (md.parent / t).resolve()
                resolved.relative_to(ROOT.resolve())
                self.assertTrue(resolved.exists(), f"Broken link {target} in {md}")
                if md.resolve() == (ROOT / "SKILL.md").resolve():
                    linked.add(resolved)
        refs = ROOT / "references"
        if refs.is_dir():
            for ref in sorted(refs.rglob("*.md")):
                self.assertIn(ref.resolve(), linked, f"Unlinked reference: {ref}")

    def test_python_files_parse_cleanly(self) -> None:
        for py in sorted(ROOT.rglob("*.py")):
            src = py.read_text(encoding="utf-8")
            self.assertIsNone(ABS_PATH_RE.search(src), f"Personal path in {py}")
            ast.parse(src, filename=str(py))


if __name__ == "__main__":
    unittest.main()
