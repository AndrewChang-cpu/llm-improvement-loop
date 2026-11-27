"""Deterministic RQ3 comparison: each test feature's loop without the skill and with skill v4.

Reads only saved files. Both loops of a feature share revision 0. MONAI-639 later moved to the dev set
(see rq3_compare_versions.py, which reports v6). Writes .experiments/rq3-metrics.json.
"""
import json
import statistics

import paper_metrics as pm

TEST_SET = json.loads((pm.ROOT / "experiments/rq3-test-set/selection.json").read_text())["tasks"]
ARMS = {t: ("rq3-test-set/baseline", "rq3-test-set/skill") for t in TEST_SET}
# Earlier skill versions, tried only on MONAI-639 while revising the skill.
MONAI_VERSIONS = {"v1": "rq3-skill-MONAI-639", "v2": "rq3-skill-v2-MONAI-639",
                  "v3": "rq3-skill-v3-MONAI-639", "v4": "rq3-skill-v4-MONAI-639"}


def arm(source, task):
    path = pm.EXP / source / "results" / task
    if not (path / "result.json").exists():
        return None
    row = pm.feature(source, path)
    if not row:
        return {"status": pm.read(path / "result.json")["status"]}
    simple = row["simplification"]
    return {"status": row["status"],
            "revisions": row["revisions"][-1]["revision"] if row["status"] == "converged" else None,
            "passes": [r["passes"] for r in row["revisions"]], "final_words": row["final_words"],
            "simplified_words": simple["after"] if simple else None,
            "accepted_rounds": simple["rounds"] if simple else None}


def main():
    rows = [{"task": t, "without": arm(a, t), "with": arm(b, t)} for t, (a, b) in ARMS.items()]
    both = [r for r in rows if r["without"] and r["with"]
            and r["without"].get("revisions") is not None and r["with"].get("revisions") is not None]
    def compare(key):
        pairs = [(r["without"][key], r["with"][key]) for r in both
                 if r["without"].get(key) is not None and r["with"].get(key) is not None]
        return {"features": len(pairs), "fewer_with_skill": sum(b < a for a, b in pairs),
                "equal": sum(a == b for a, b in pairs), "more_with_skill": sum(b > a for a, b in pairs),
                "median_without": statistics.median(a for a, _ in pairs) if pairs else None,
                "median_with": statistics.median(b for _, b in pairs) if pairs else None}
    report = {"rows": rows,
              "summary": {k: compare(k) for k in ("revisions", "final_words", "simplified_words", "accepted_rounds")},
              "monai_skill_versions": {v: arm(s, "Project-MONAI__MONAI-639") for v, s in MONAI_VERSIONS.items()}}
    (pm.EXP / "rq3-metrics.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
