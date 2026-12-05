"""Site data and copy tests (scripts/build_site_data.py, scripts/views.py, web/src/lib/views/).

Run: python -I -m unittest discover -s tests
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "web" / "src" / "lib" / "data"
VIEWS = ROOT / "web" / "src" / "lib" / "views"
VERDICT_PAGE = VIEWS / "Verdict.svelte"
OUTPUTS = ("verdict.json", "grid.json", "drills.json", "drift.json", "method.json")
QS = ("1", "2", "3", "4")

# Owner copy, verbatim (PLAN step 7). The page must carry it unedited.
MAX_INTRO = ("Finance already has a name for this number: the rebate reserve. It gets booked every quarter "
             "from an estimate. Reserve Math works the same number out from the program rules instead, and "
             "shows where the two disagree.")
MAX_DIRECTION = ("Over-accrued is the total, not the pattern. Four booking methods pushed the books up and one "
                 "pulled them down hard, and the mix decided the sign. Same rules, same claims, a different mix "
                 "of methods, and Galewick could have been under-reserved instead.")
# Every placeholder still open for Max (R9). Removing one without his text fails here.
OPEN_PLACEHOLDERS = sorted([
    "[MAX: view 2 intro]", "[MAX: view 2 verdict sentence]",
    "[MAX: view 3 intro]", "[MAX: view 3 verdict sentence]",
    "[MAX: view 4 intro]", "[MAX: view 4 verdict sentence]",
    "[MAX: view 5 intro]",
])


def squash(s):
    return " ".join(s.split())


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def markup(path):
    """Svelte markup only: no script, no style."""
    s = path.read_text(encoding="utf-8")
    s = re.sub(r"<script>.*?</script>", "", s, flags=re.S)
    return re.sub(r"<style>.*?</style>", "", s, flags=re.S)


class Reproducible(unittest.TestCase):
    def test_committed_site_data_is_what_the_script_writes_from_the_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            shutil.copytree(ROOT / "scripts", t / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copytree(ROOT / "vendor", t / "vendor", ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copytree(ROOT / "build", t / "build")
            subprocess.run([sys.executable, "-I", str(t / "scripts" / "build_site_data.py")], check=True,
                           capture_output=True)
            for name in OUTPUTS:
                out = t / "web" / "src" / "lib" / "data" / name
                self.assertEqual(out.read_text(encoding="utf-8"), (DATA / name).read_text(encoding="utf-8"), name)


class VerdictData(unittest.TestCase):
    def setUp(self):
        self.v = load("verdict.json")
        self.a = json.loads((ROOT / "build" / "accruals.json").read_text(encoding="utf-8"))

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

    def test_max_direction_sentence_still_matches_the_policy_split(self):
        # "Four booking methods pushed the books up and one pulled them down", "Over-accrued is the total".
        up = [p for p in self.v["policies"] if p["gap_cents"] > 0]
        down = [p for p in self.v["policies"] if p["gap_cents"] < 0]
        self.assertEqual((len(up), len(down)), (4, 1), "Max's direction sentence no longer matches the data")
        self.assertGreater(self.v["gap_cents"], 0)


class ViewData(unittest.TestCase):
    def setUp(self):
        self.a = json.loads((ROOT / "build" / "accruals.json").read_text(encoding="utf-8"))
        self.rows = {r["member_id"]: r for r in self.a["rows"]}

    def test_grid_cells_are_the_artifact_cells_and_rows_sum_to_program_and_total(self):
        g = load("grid.json")
        for p in g["programs"]:
            for m in p["members"]:
                for q in QS:
                    self.assertEqual(m["cells"][q]["gap_cents"], self.rows[m["id"]]["cells"][q]["gap_cents"])
                    self.assertEqual(m["cells"][q]["driver"], self.rows[m["id"]]["cells"][q]["driver"])
            for q in QS:
                self.assertEqual(sum(m["cells"][q]["gap_cents"] for m in p["members"]), p["quarter_gap_cents"][q])
            self.assertEqual(sum(m["year_gap_cents"] for m in p["members"]), p["year_gap_cents"])
        self.assertEqual(sum(p["year_gap_cents"] for p in g["programs"]), g["total"]["year_gap_cents"])
        self.assertEqual(sum(len(p["members"]) for p in g["programs"]), len(self.a["rows"]))

    def test_grid_no_gap_cells_are_unshaded_and_every_other_cell_is_shaded(self):
        for p in load("grid.json")["programs"]:
            for m in p["members"]:
                for c in m["cells"].values():
                    self.assertEqual(c["size"] == 0, c["driver"] == "no_gap")

    def test_drilled_cells_follow_the_stated_rule(self):
        # Rule (D17): largest |gap| per driver; ties to the lower member id, then the earlier quarter;
        # cells whose correction does not shrink the gap are excluded. Re-derived here independently.
        d = load("drills.json")
        for drill in d["drills"]:
            cands = []
            for r in self.a["rows"]:
                for q in QS:
                    c = r["cells"][q]
                    if c["driver"] == drill["driver"] and abs(c["residual_cents"]) < abs(c["gap_cents"]):
                        cands.append((-abs(c["gap_cents"]), r["member_id"], int(q)))
            _, member, q = min(cands)
            self.assertEqual((drill["member"], drill["quarter"]), (member, q), drill["driver"])
        self.assertEqual([x["driver"] for x in d["drills"]],
                         ["ineligible_volume", "stale_booking_rate", "retro_not_applied"])

    def test_drilled_figures_tie_to_the_artifact_cell(self):
        for drill in load("drills.json")["drills"]:
            c = self.rows[drill["member"]]["cells"][str(drill["quarter"])]
            self.assertEqual((drill["booked_cents"], drill["earned_cents"], drill["gap_cents"], drill["residual_cents"]),
                             (c["booked_cents"], c["earned_cents"], c["gap_cents"], c["residual_cents"]))
            self.assertEqual(drill["corrected_booked_cents"] - drill["earned_cents"], drill["residual_cents"])

    def test_constant_gap_rows_are_d003_d005_d020(self):
        # Owner view note: the constant-gap rows are explained in view 3, not hidden.
        self.assertEqual([s["member"] for s in load("drills.json")["stale_rows"]], ["D003", "D005", "D020"])

    def test_drift_runs_to_zero_after_the_year_end_adjustment(self):
        r = load("drift.json")
        run = 0
        for x in r["quarters"]:
            run += x["in_quarter_gap_cents"]
            self.assertEqual(run, x["to_date_gap_cents"])
        self.assertEqual(run + r["year_end_adjustment_cents"], 0)
        self.assertEqual(r["year_end_adjustment_cents"], self.a["year_end_adjustment_cents"])

    def test_method_counts_sum_to_the_cells(self):
        m = load("method.json")
        self.assertEqual(sum(d["cells"] for d in m["drivers"]), m["cells"])
        no_gap = next(d["cells"] for d in m["drivers"] if d["key"] == "no_gap")
        self.assertEqual(m["control_cells"] + m["luck_cells"], no_gap)
        self.assertEqual(m["over_cells"] + m["under_cells"] + no_gap, m["cells"])
        self.assertEqual(len(m["f2"]), 4)
        self.assertEqual(len(m["timing"]), 1)


class PageCopy(unittest.TestCase):
    def setUp(self):
        self.verdict = VERDICT_PAGE.read_text(encoding="utf-8")
        self.views = {p.name: p.read_text(encoding="utf-8") for p in sorted(VIEWS.glob("*.svelte"))}

    def test_max_intro_sentence_is_on_the_page_verbatim(self):
        self.assertIn(MAX_INTRO, squash(self.verdict))

    def test_max_direction_sentence_replaces_the_placeholder_verbatim(self):
        self.assertIn(MAX_DIRECTION, squash(self.verdict))
        self.assertNotIn("[MAX: direction sentence]", self.verdict)

    def test_no_gap_stat_says_quarters_checked(self):
        self.assertIn("quarters checked where finance booked", squash(self.verdict))

    def test_no_view_calls_the_84_quarters_agreement_quarters(self):
        # R9: the install bonus is not an agreement, so the 84 are "quarters checked".
        for name, s in self.views.items():
            self.assertNotIn("agreement quarters", squash(s).lower(), name)

    def test_chart_title_and_subtitle_are_separate_blocks(self):
        self.assertRegex(self.verdict, r'<div id="split-title" class="chart-title">')
        self.assertRegex(self.verdict, r'<p class="chart-sub">')

    def test_open_placeholders_are_exactly_the_expected_list(self):
        found = sorted(m for s in self.views.values() for m in re.findall(r"\[MAX: [^\]]+\]", s))
        self.assertEqual(found, OPEN_PLACEHOLDERS)

    def test_no_view_has_em_or_en_dashes(self):
        for name, s in self.views.items():
            for ch in ("—", "–"):
                self.assertNotIn(ch, s, f"{name}: found {ch!r}")

    def test_no_view_types_a_dollar_figure_by_hand(self):
        # Every number is artifact-fed. Allowed literals: $50 (the tolerance floor, R3) and $100 (the
        # control rows' rounding, DESIGN section 5), both frozen design, not results.
        for name in self.views:
            text = re.sub(r"\$(50|100)\b", "", markup(VIEWS / name))
            self.assertEqual(re.findall(r"\$\d", text), [], f"{name}: a dollar figure is typed into the page")


if __name__ == "__main__":
    unittest.main()
