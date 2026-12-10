"""Write the figures into README.md from the build artifacts (house pattern from Payout Math).

README.md holds two generated blocks, `findings` and `stack`, between
<!-- generated:NAME:begin --> and <!-- generated:NAME:end --> markers. This script replaces their
contents. Every number in the README lives inside a generated block. The prose outside them carries
no digits at all, and tests/test_readme.py enforces both rules.

Inputs: web/src/lib/data/verdict.json, method.json, drift.json (written by build_site_data.py),
        web/package.json, web/static/lailara/lailara-frame.css, .github/workflows/deploy.yml
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "web" / "src" / "lib" / "data"


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def usd(cents):
    return "${:,}".format((abs(cents) + 50) // 100)


def exact(cents):
    return "{}${:,.2f}".format("−" if cents < 0 else "+", abs(cents) / 100)


def pct(part, whole):
    return f"{abs(part) * 100 / whole:.1f}%"


def findings():
    v, m, d = load("verdict.json"), load("method.json"), load("drift.json")
    gap, word = v["gap_cents"], "over-accrued" if v["gap_cents"] > 0 else "under-accrued"
    progs = "; ".join(
        f"{p['label'].lower()} ({p['rows']} {'program' if p['rows'] == 1 else 'agreements'}) "
        f"{usd(p['booked_cents'])} booked against {usd(p['earned_cents'])} earned"
        for p in v["programs"])
    methods = "; ".join(f"{p['label'].lower()} {exact(p['gap_cents'])}" for p in v["policies"])
    misses = ", ".join(f"{x['label'].lower()} {x['cells']}"
                       for x in sorted(m["drivers"], key=lambda x: -x["cells"]) if x["key"] != "no_gap")
    q3 = d["quarters"][2]["to_date_gap_cents"]
    return "\n".join([
        f"- **Galewick's books carried {usd(v['booked_cents'])} of rebate reserve at the {v['program_year']} "
        f"year-end close. The program rules say {usd(v['earned_cents'])} was earned. The reserve was {word} by "
        f"{usd(gap)} ({pct(gap, v['earned_cents'])}).**",
        f"- By program: {progs}.",
        f"- By booking method, the gap through Q{v['quarter']}: {methods}. They sum to the "
        f"{exact(gap)} total. Four methods pushed the reserve up and one pulled it down; the mix decided the sign.",
        f"- Where finance was right: {v['cells_no_gap']} of {v['cells']} quarters landed inside the band "
        f"(2% of earned or $50). {m['control_cells']} were agreements finance checked against the rules before "
        f"booking; {m['luck_cells']} landed there under the method itself.",
        f"- Where it missed: {m['over_cells']} quarters over-accrued and {m['under_cells']} under. Each miss is "
        f"assigned one driver by the rule frozen in DESIGN: {misses}.",
        f"- The gap built through the year: by the end of Q3 the books carried {usd(q3)} more reserve than the "
        f"rules supported. The year-end entry of {exact(d['year_end_adjustment_cents'])} replaces the estimate "
        "with the earned amount.",
        f"- Booking methods were drawn once from seed {m['seed']} (SHA-256 of `{m['seed_string']}`, "
        f"mod 2^32). Earned uses every claim and purchase on record as of {m['record_as_of']}.",
    ])


def stack():
    pkg = json.loads((ROOT / "web" / "package.json").read_text(encoding="utf-8"))["devDependencies"]
    frame = re.search(r"lailara-frame\.css — v([\d.]+)",
                      (ROOT / "web/static/lailara/lailara-frame.css").read_text(encoding="utf-8")).group(1)
    wf = (ROOT / ".github/workflows/deploy.yml").read_text(encoding="utf-8")
    py = re.search(r'python-version: "([\d.]+)"', wf).group(1)
    reusable = re.search(r"uses: (lailarallc/reusable-workflows/\S+)", wf).group(1)
    return "\n".join([
        f"- Python {py}, standard library only: earned, booking draw, site data, README figures, tests.",
        f"- SvelteKit static site: `@sveltejs/kit` {pkg['@sveltejs/kit']}, `svelte` {pkg['svelte']}, "
        f"`@sveltejs/adapter-static` {pkg['@sveltejs/adapter-static']}, `@sveltejs/vite-plugin-svelte` "
        f"{pkg['@sveltejs/vite-plugin-svelte']}, `vite` {pkg['vite']}.",
        f"- Lailara frame v{frame}, vendored in `web/static/lailara/`.",
        f"- Cloudflare Pages, deployed by `{reusable}` after a CI job re-runs the pipeline and refuses stale "
        "artifacts.",
    ])


def render(text):
    for name, body in (("findings", findings()), ("stack", stack())):
        pat = re.compile(rf"(<!-- generated:{name}:begin -->\n)(?:.*?\n)?(<!-- generated:{name}:end -->)", re.S)
        if not pat.search(text):
            raise SystemExit(f"README.md is missing the generated:{name} block")
        text = pat.sub(lambda m: m.group(1) + body + "\n" + m.group(2), text)
    return text


def main():
    path = ROOT / "README.md"
    path.write_text(render(path.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    print("README.md generated blocks written")


if __name__ == "__main__":
    main()
