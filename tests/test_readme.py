"""README figures (scripts/build_readme.py). Run: python -I -m unittest discover -s tests"""

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_readme  # noqa: E402

README = ROOT / "README.md"


class Readme(unittest.TestCase):
    def setUp(self):
        self.text = README.read_text(encoding="utf-8")

    def test_committed_readme_matches_the_generator(self):
        self.assertEqual(self.text, build_readme.render(self.text),
                         "README.md is stale: run python -I scripts/build_readme.py")

    def test_readme_has_no_hand_entered_numbers(self):
        blocks = re.findall(r"<!-- generated:(\w+):begin -->", self.text)
        self.assertEqual(sorted(blocks), ["findings", "stack"])
        outside = re.sub(r"<!-- generated:(\w+):begin -->.*?<!-- generated:\1:end -->", "", self.text, flags=re.S)
        self.assertEqual(re.findall(r"\d", outside), [])

    def test_readme_verdict_matches_the_page_data(self):
        v = json.loads((ROOT / "web/src/lib/data/verdict.json").read_text(encoding="utf-8"))
        for cents in (v["booked_cents"], v["earned_cents"], v["gap_cents"]):
            amount = re.escape(build_readme.usd(cents))
            self.assertRegex(self.text, rf"(?<![\d,]){amount}(?![\d,])")

    def test_method_split_in_readme_sums_to_the_gap(self):
        v = json.loads((ROOT / "web/src/lib/data/verdict.json").read_text(encoding="utf-8"))
        line = next(l for l in self.text.splitlines() if l.startswith("- By booking method"))
        parts = [build_readme.exact(p["gap_cents"]) for p in v["policies"]]
        for p in parts:
            self.assertIn(p, line)
        self.assertEqual(sum(p["gap_cents"] for p in v["policies"]), v["gap_cents"])

    def test_readme_names_no_preview_host(self):
        # Live URLs use lailarallc.com subdomains only (README standard).
        self.assertNotIn("pages.dev", self.text)

    def test_readme_live_line_is_the_launch_domain(self):
        # D19: added at launch (R14), template format, no call to action.
        live = [line for line in self.text.splitlines() if line.startswith("**Live:**")]
        self.assertEqual(live, ["**Live:** https://reservemath.lailarallc.com"])


if __name__ == "__main__":
    unittest.main()
