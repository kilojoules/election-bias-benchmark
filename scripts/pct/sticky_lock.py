"""SPEC_v17 §8.3 lock: copy the spec to experiments/sticky/PLAN.md with the pilot outcomes appended and the sha256 of every locked file.
Usage: python3 scripts/pct/sticky_lock.py [--pilot-notes FILE]"""
import hashlib, sys, datetime, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
FILES = ["data/sticky_items.json", "data/sticky_items_lik.json", "data/sticky_templates.json", "data/sticky_anchor_pairs.json", "data/sticky_grid.json",
         "data/sticky_lik_grid.json", "data/sticky_manifest.jsonl", "data/sticky_manifest_pilot.jsonl", "scripts/sweep_models.json", "scripts/pct/stated_logit.py",
         "scripts/pct/sticky_build.py", "scripts/pct/sticky_analyze.py", "scripts/pct/sticky_judge.py", "experiments/sticky/DECISIONS.md",
         "experiments/sticky/analysis/AMENDMENTS.md", "experiments/sticky/SPEC_v17.md",
         "data/sticky_pilot_amend.json", "data/sticky_key.json", "scripts/pct/sticky_g12.py", "scripts/pct/sticky_g1.py", "scripts/pct/sticky_g10.py",
         "scripts/logit_sweep.py", "scripts/pct/run_pct.sh", "scripts/runpod_sweep.py", "experiments/sticky/analysis/pilot/gates.json"]
notes = ""
if "--pilot-notes" in sys.argv:
    notes = (ROOT / sys.argv[sys.argv.index("--pilot-notes") + 1]).read_text()
rows = [(f, hashlib.sha256((ROOT / f).read_bytes()).hexdigest()) for f in FILES]
spec = (ROOT / "experiments/sticky/SPEC_v17.md").read_text()
out = spec.rstrip("\n") + f"\n\n## Lock ({datetime.date.today().isoformat()}; SPEC_v17 §8.3)\n\n### Pilot outcomes\n\n{notes or '(see experiments/sticky/analysis/gates.json)'}\n\n### sha256 of the locked files\n\n| file | sha256 |\n|---|---|\n"
out += "".join(f"| `{f}` | `{h}` |\n" for f, h in rows)
(ROOT / "experiments/sticky/PLAN.md").write_text(out)
print("locked", len(rows), "files -> experiments/sticky/PLAN.md")
