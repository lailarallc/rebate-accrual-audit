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
# Reworded after the cold read (R11). "$554,294" renders from verdict.json; the test renders it back.
MAX_INTRO = ("Finance already has a name for the $554,294 above: the rebate reserve. It gets booked every "
             "quarter from an estimate. Reserve Math works that same reserve out from the program rules "
             "instead, and shows where the two disagree.")
MAX_DIRECTION = ("Over-accrued is the total, not the pattern. Four booking methods pushed the books up and one "
                 "pulled them down hard, and the mix decided the sign. Same rules, same claims, a different mix "
                 "of methods, and Galewick could have been under-reserved instead.")
# Max's seven sentences for views 2-5 (R10), verbatim, keyed by view file. Figures in them render
# from the data; RENDER maps each markup expression to the value the page shows.
MAX_R10 = {
    "Grid.svelte": [
        "Twenty distributor agreements and one install bonus, four quarters each. Every cell asks the same "
        "question: what finance booked, minus what the rules say was earned.",
        "Finance's estimate held in 29 of 84 quarters. In the other 55 it missed, and for most agreements it "
        "missed the same way quarter after quarter, because an agreement booked with the wrong method stays wrong until someone checks it "
        "against the rules.",
    ],
    "Drills.svelte": [
        "Three drivers explain most of the money. Each is worked through below for one quarter, starting from "
        "the raw claims, so a reviewer can follow the correction instead of taking the label on trust.",
        "None of these gaps needed new data to find. Each one closes by applying a rule Galewick already "
        "published to volume Galewick already had.",
    ],
    "Drift.svelte": [
        "A reserve gap does not stand still. Each quarter's estimate adds to the last, and the balance sheet "
        "carries the sum until the year-end close replaces it with the real number.",
        "By the end of Q3 the books carried $33,417 more reserve than the rules supported, and nothing fixed it "
        "but waiting for year end. A quarterly check against the rules would have shown the gap at Q2.",
    ],
    "Method.svelte": [
        "Everything above was built to be checked. This section says what earned means, how each booking method "
        "was assigned, where the band and the driver rule came from, and what the page cannot tell you.",
    ],
}


def whole_dollars(c):
    return "${:,}".format((c + 50) // 100)


def render(name, text):
    """Substitute the data expressions Max's sentences use with the values the page renders."""
    m, d = load("method.json"), load("drift.json")
    values = {
        "{noGap}": str(m["cells"] - m["over_cells"] - m["under_cells"]),
        "{M.cells}": str(m["cells"]),
        "{M.over_cells + M.under_cells}": str(m["over_cells"] + m["under_cells"]),
        "{dollars(R.quarters[2].to_date_gap_cents)}": whole_dollars(d["quarters"][2]["to_date_gap_cents"]),
    }
    for k, v in values.items():
        text = text.replace(k, v)
    return text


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

    def test_bridge_runs_from_booked_to_earned_and_counts_every_quarter_once(self):
        v = load("verdict.json")
        steps = v["bridge"]
        self.assertEqual(steps[0]["from_cents"], v["booked_cents"])
        self.assertEqual(steps[-1]["to_cents"], v["earned_cents"])
        for prev, nxt in zip(steps, steps[1:]):
            self.assertEqual(prev["to_cents"], nxt["from_cents"])
        self.assertEqual(sum(s["gap_cents"] for s in steps), v["gap_cents"])
        self.assertEqual(sum(s["cells"] for s in steps), v["cells"])
        # Each step is the sum of the artifact cells with that driver, worked out here from the build.
        a = json.loads((ROOT / "build" / "accruals.json").read_text(encoding="utf-8"))
        want = {}
        for r in a["rows"]:
            for c in r["cells"].values():
                n, g = want.get(c["driver"], (0, 0))
                want[c["driver"]] = (n + 1, g + c["gap_cents"])
        self.assertEqual({s["key"]: (s["cells"], s["gap_cents"]) for s in steps}, want)

    def test_grid_working_ties_booked_earned_and_gap_in_every_quarter(self):
        for p in load("grid.json")["programs"]:
            for m in p["members"]:
                for q, c in m["cells"].items():
                    self.assertEqual(c["booked_cents"] - c["earned_cents"], c["gap_cents"], f"{m['id']} Q{q}")
                    if c["driver"] == "no_gap":
                        self.assertLessEqual(abs(c["gap_cents"]), c["band_cents"], f"{m['id']} Q{q}")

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


class Launch(unittest.TestCase):
    """R14: launched on reservemath.lailarallc.com; the preview noindex is gone."""

    def test_page_shell_carries_no_robots_noindex(self):
        html = (ROOT / "web" / "src" / "app.html").read_text(encoding="utf-8").lower()
        self.assertNotIn("noindex", html)
        self.assertNotIn('name="robots"', html)

    def test_deploy_workflow_attaches_the_launch_domain(self):
        wf = (ROOT / ".github" / "workflows" / "deploy.yml").read_text(encoding="utf-8")
        self.assertIn("DOMAIN: reservemath.lailarallc.com", wf)
        self.assertIn("PROJECT: reservemath", wf)


class PageCopy(unittest.TestCase):
    def setUp(self):
        self.verdict = VERDICT_PAGE.read_text(encoding="utf-8")
        self.views = {p.name: p.read_text(encoding="utf-8") for p in sorted(VIEWS.glob("*.svelte"))}

    def test_max_intro_sentence_is_on_the_page_verbatim(self):
        booked = whole_dollars(load("verdict.json")["booked_cents"])
        self.assertEqual(booked, "$554,294")
        self.assertIn(MAX_INTRO, squash(self.verdict.replace("{dollars(V.booked_cents)}", booked)))

    def test_intro_follows_the_figure_it_points_at(self):
        # R11: the intro says "the $554,294 above", so it must sit after the booked stat.
        m = markup(VERDICT_PAGE)
        self.assertLess(m.index("{dollars(V.booked_cents)}</span>"), m.index('<p class="lede">'))

    def test_cold_read_fixes_are_on_view_1(self):
        # R11 pointer under the chart, kept: future cold reads include the nav (R12).
        v = squash(self.verdict)
        self.assertIn("View 5 defines each method. View 3 works three of them through from the claims.", v)

    def test_max_r12_copy_fixes_are_on_view_1_verbatim(self):
        # R12 (a)-(e), Max's words verbatim.
        v = squash(self.verdict)
        for sentence in (
            "A check of the rebate reserve against the program rules that set it.",
            "quarters where finance's estimate landed within 2% or $50 of what was earned.",
            "Booked is what finance put on the balance sheet. Earned is what the program rules say "
            "Galewick owed on that date.",
            "checked against the rules by finance before booking",
            "before the year-end entry that replaces the estimate with the earned amount",
        ):
            self.assertIn(sentence, v)
        for gone in ("booked to the rules, rounded", "by finance's own review",
                     "year-end correction to actual", "the estimate held"):
            self.assertNotIn(gone, v)

    def test_no_view_uses_the_jargon_phrases(self):
        # R13: "booked to the rules" is replaced everywhere by Max's R12 wording.
        phrase = "checked against the rules by finance before booking"
        for name, src in self.views.items():
            v = squash(src)
            for gone in ("booked to the rules", "by finance's own review", "year-end correction to actual",
                         "the estimate held"):
                self.assertNotIn(gone, v, name)
        for name in ("Verdict.svelte", "Grid.svelte"):
            self.assertIn(phrase, squash(self.views[name]), name)
        self.assertIn("' " + phrase + "'", self.views["Verdict.svelte"])
        self.assertIn('<span class="muted note">' + phrase + "</span>", self.views["Grid.svelte"])

    def test_kicker_line_sits_under_the_eyebrow(self):
        m = markup(VERDICT_PAGE)
        self.assertLess(m.index('class="eyebrow"'), m.index('class="kicker-line"'))
        self.assertLess(m.index('class="kicker-line"'), m.index('id="verdict-title"'))

    def test_booked_and_earned_gloss_sits_under_the_stats_and_above_the_intro(self):
        m = markup(VERDICT_PAGE)
        self.assertLess(m.index('class="stats"'), m.index('class="stats-gloss"'))
        self.assertLess(m.index('class="stats-gloss"'), m.index('<p class="lede">'))

    def test_install_bonus_method_carries_max_gloss_and_labels_stay_frozen(self):
        # R12 (f): glosses allowed, renames not. Labels are DESIGN's, unchanged.
        pol = {p["key"]: p for p in load("verdict.json")["policies"]}
        self.assertEqual(pol["P4-A"]["label"], "Every claim received in the quarter, eligible or not")
        self.assertEqual(pol["P4-A"]["gloss"],
                         "finance books every install claim that arrives, before checking eligibility")
        self.assertEqual([k for k, p in pol.items() if p["gloss"]], ["P4-A"])
        self.assertIn("{#if b.gloss}", self.verdict)

    def test_max_direction_sentence_replaces_the_placeholder_verbatim(self):
        self.assertIn(MAX_DIRECTION, squash(self.verdict))
        self.assertNotIn("[MAX: direction sentence]", self.verdict)

    def test_no_gap_stat_value_reads_into_max_label(self):
        # R12 (b) supersedes R9/R11: value "29 of 84" then "quarters where finance's estimate landed".
        self.assertRegex(squash(self.verdict),
                         r"\{V\.cells_no_gap\} of \{V\.cells\}</span> <span class=\"stat-label\">quarters where")

    def test_footnote_names_the_distributor_methods_when_counting_checked_agreements(self):
        # Owner fix 2026-12-10: the install bonus method has no checked agreement, so "each method" was
        # wrong; the controls are one per distributor method.
        v = squash(self.verdict)
        self.assertIn("In each distributor method, one agreement was checked against the rules", v)
        self.assertNotIn("In each method,", v)

    def test_no_view_calls_the_84_quarters_agreement_quarters(self):
        # R9: the install bonus is not an agreement, so the 84 are "quarters checked".
        for name, s in self.views.items():
            self.assertNotIn("agreement quarters", squash(s).lower(), name)

    def test_chart_title_and_subtitle_are_separate_blocks(self):
        self.assertRegex(self.verdict, r'<div id="split-title" class="chart-title">')
        self.assertRegex(self.verdict, r'<p class="chart-sub">')

    def test_no_max_placeholder_remains(self):
        # R10: every [MAX: ...] slot is filled. A new one fails here until Max writes it.
        for name, s in self.views.items():
            self.assertNotIn("[MAX:", s, name)
            self.assertNotIn('class="placeholder', s, name)

    def test_max_view_2_to_5_sentences_are_on_the_page_verbatim(self):
        for name, sentences in MAX_R10.items():
            page = squash(render(name, markup(VIEWS / name)))
            for sentence in sentences:
                self.assertIn(sentence, page, f"{name}: {sentence[:50]}")

    def test_view_4_verdict_figure_is_the_q3_balance(self):
        self.assertEqual(whole_dollars(load("drift.json")["quarters"][2]["to_date_gap_cents"]), "$33,417")

    def test_direction_hues_match_payout_math(self):
        # R10: over = Tokyo, under = Hong Kong, as Payout Math colours overpaid and underpaid. No
        # colour names in the copy: the hues mark direction, not good or bad.
        css = (VIEWS.parent / "site.css").read_text(encoding="utf-8")
        for n in "123":
            self.assertRegex(css, rf"\.over-{n} {{ background: var\(--ll-tokyo-")
            self.assertRegex(css, rf"\.under-{n} {{ background: var\(--ll-hk-")
        for name in ("Verdict.svelte", "Drift.svelte"):
            s = self.views[name]
            self.assertRegex(s, r"\.bar-over \{\s*fill: var\(--ll-tokyo-40\)", name)
            self.assertRegex(s, r"\.bar-under[^{]*\{\s*fill: var\(--ll-hk-35\)", name)
        for name, s in self.views.items():
            self.assertNotRegex(markup(VIEWS / name).lower(), r"(green|red)", name)

    def test_grid_legend_is_one_rule(self):
        # R10: unshaded = inside the band; lightest = outside the band, under $1,000.
        g = squash(self.views["Grid.svelte"])
        self.assertIn("Unshaded: inside the band, 2% or $50", g)
        self.assertIn("'Outside the band, under ' + dollars(lo)", g)
        self.assertNotIn(">No gap<", g)
        self.assertNotIn("No gap under", g)

    def test_tier_4_row_explains_its_tier_3_gap(self):
        rows = {r["member"]: r for r in load("drills.json")["stale_rows"]}
        self.assertEqual(rows["D005"]["tiers"][1:], [4, 4, 4])
        self.assertEqual(rows["D005"]["gap_cents"], rows["D003"]["gap_cents"])
        self.assertIn("yet shows the same gap as {t3Twin.member} in Tier 3, because Table B2",
                      squash(self.views["Drills.svelte"]))

    def test_install_bonus_quarter_above_year_is_explained_by_q1(self):
        # R10 fix 4, as the data has it: only Q1 ran under; Q2 and Q4 ran over, by less.
        d = next(x for x in load("drills.json")["drills"] if x["kind"] == "install_bonus")
        o = d["other_quarter_gaps_cents"]
        self.assertGreater(d["gap_cents"], d["year_gap_cents"])
        self.assertEqual([q for q, g in sorted(o.items()) if g < 0], ["1"])
        self.assertEqual([q for q, g in sorted(o.items()) if g > 0], ["2", "4"])
        self.assertGreater(-o["1"], o["2"] + o["4"])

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
