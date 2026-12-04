"""View 1 data and copy tests (scripts/build_site_data.py, web/src/routes/+page.svelte).

Run: python -I -m unittest discover -s tests
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERDICT = ROOT / "web" / "src" / "lib" / "data" / "verdict.json"
PAGE = ROOT / "web" / "src" / "routes" / "+page.svelte"

# Owner copy, verbatim (PLAN step 7). The page must carry it unedited.
MAX_INTRO = ("Finance already has a name for this number: the rebate reserve. It gets booked every quarter "
             "from an estimate. Reserve Math works the same number out from the program rules instead, and "
             "shows where the two disagree.")


def squash(s):
    return " ".join(s.split())


class VerdictData(unittest.TestCase):
    def setUp(self):
        self.v = json.loads(VERDICT.read_text(encoding="utf-8"))
        self.a = json.loads((ROOT / "build" / "accruals.json").read_text(encoding="utf-8"))

    def test_committed_verdict_is_what_the_script_writes_from_the_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            shutil.copytree(ROOT / "scripts", t / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copytree(ROOT / "build", t / "build")
            subprocess.run([sys.executable, "-I", str(t / "scripts" / "build_site_data.py")], check=True,
                           capture_output=True)
            out = t / "web" / "src" / "lib" / "data" / "verdict.json"
            self.assertEqual(out.read_text(encoding="utf-8"), VERDICT.read_text(encoding="utf-8"))

    def test_headline_equals_the_q4_portfolio_to_date_totals(self):
        p = self.a["portfolio"]["4"]
        self.assertEqual((self.v["booked_cents"], self.v["earned_cents"], self.v["gap_cents"]),
                         (p["to_date_booked_cents"], p["to_date_earned_cents"], p["to_date_gap_cents"]))

    def test_policy_split_sums_to_the_headline_gap(self):
        self.assertEqual(sum(p["gap_cents"] for p in self.v["policies"]), self.v["gap_cents"])

    def test_program_rows_sum_to_the_headline(self):
        for k in ("booked_cents", "earned_cents", "gap_cents"):
            self.assertEqual(sum(p[k] for p in self.v["programs"]), self.v[k], k)

    def test_no_gap_count_matches_the_cells(self):
        cells = [c for r in self.a["rows"] for c in r["cells"].values()]
        self.assertEqual(self.v["cells"], len(cells))
        self.assertEqual(self.v["cells_no_gap"], sum(1 for c in cells if c["driver"] == "no_gap"))


class PageCopy(unittest.TestCase):
    def setUp(self):
        self.page = PAGE.read_text(encoding="utf-8")

    def test_max_intro_sentence_is_on_the_page_verbatim(self):
        self.assertIn(MAX_INTRO, squash(self.page))

    def test_direction_sentence_placeholder_is_still_open(self):
        self.assertIn("[MAX: direction sentence]", self.page)

    def test_page_has_no_em_or_en_dashes(self):
        for ch in ("—", "–"):
            self.assertNotIn(ch, self.page, f"found {ch!r}")

    def test_page_types_no_dollar_figure_by_hand(self):
        # Every number is artifact-fed; a literal "$1" through "$9" in markup would be typed.
        import re
        markup = self.page.split("<style>")[0].split("</script>", 1)[1]
        self.assertEqual(re.findall(r"\$\d", markup.replace("$50", "")), [],
                         "a dollar figure is typed into the page (the $50 tolerance floor is frozen copy)")


if __name__ == "__main__":
    unittest.main()
