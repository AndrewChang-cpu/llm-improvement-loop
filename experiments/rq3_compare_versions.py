"""Deterministic per-feature table of RQ3 skill versions: revisions to converge, converged words,
simplified words, and accepted simplification rounds.

Reads only saved files. Usage: python3 experiments/rq3_compare_versions.py BEST_VERSION
(for example v6). Prints the dev-set and test-set tables and writes .experiments/rq3-versions.json.
"""
import json
import sys

import paper_metrics as pm
from rq3_metrics import TEST_SET, arm

# Features used to choose versions: MONAI-639 (held out from the training analysis) and three training features.
DEV_SET = ["Project-MONAI__MONAI-639", "EleutherAI__lm-evaluation-harness-1566", "Textualize__textual-1605",
           "astropy__astropy-13094"]
# Each dev feature's no-skill run, whose revision 0 every skill run reuses.
DEV_BASELINE = {"EleutherAI__lm-evaluation-harness-1566": "manual-claude-low-v2",
                "Textualize__textual-1605": "manual-claude-low-ghc",
                "astropy__astropy-13094": "manual-claude-low-ghc", "Project-MONAI__MONAI-639": "claude-low-windows-200"}


def dev_arms():
    versions = sorted((p.name for p in (pm.EXP / "rq3-dev").glob("v*") if p.is_dir()), key=lambda v: int(v[1:]))
    return {t: {"baseline": DEV_BASELINE[t],
                **({"v4": "rq3-skill-v4-MONAI-639"} if t == "Project-MONAI__MONAI-639" else {}),
                **{v: f"rq3-dev/{v}" for v in versions}} for t in DEV_SET}


def test_arms(best):
    # Only held-out features whose v4 loop converged and was simplified.
    return {t: {"baseline": "rq3-test-set/baseline", "v4": "rq3-test-set/skill", best: f"rq3-test-set/skill-{best}"}
            for t in TEST_SET if (pm.EXP / "rq3-test-set/skill/simplification" / t / "result.json").exists()}


def table(arms):
    rows = []
    for task, sources in arms.items():
        for name, source in sources.items():
            row = arm(source, task) or {"status": "missing"}
            rows.append({"task": task, "arm": name, "status": row["status"], "revisions": row.get("revisions"),
                         "converged_words": row.get("final_words") if row["status"] == "converged" else None,
                         "simplified_words": row.get("simplified_words"),
                         "accepted_rounds": row.get("accepted_rounds")})
    return rows


def show(title, rows):
    print(f"\n{title}\n{'task':42} {'arm':9} {'status':15} {'rev':>3} {'conv':>5} {'simp':>5} {'rnds':>4}")
    for r in rows:
        print(f"{r['task']:42} {r['arm']:9} {r['status']:15} " + " ".join(
            f"{'-' if r[k] is None else r[k]:>{w}}" for k, w in
            (("revisions", 3), ("converged_words", 5), ("simplified_words", 5), ("accepted_rounds", 4))))


def main():
    best = sys.argv[1] if len(sys.argv) > 1 else None
    report = {"dev": table(dev_arms()), "test": table(test_arms(best)) if best else None, "best": best}
    show("Dev set", report["dev"])
    if best:
        show("Test set", report["test"])
    (pm.EXP / "rq3-versions.json").write_text(json.dumps(report, indent=1) + "\n")


if __name__ == "__main__":
    main()
