#!/usr/bin/env python3
"""Select nine held-out RQ3 test features from FEA-Bench repositories no earlier experiment sampled.

Selection: the repositories with no feature in any earlier manifest or result folder; a seeded uniform
sample of nine of them, then one seeded uniform PR from each. Entries are copied from the full
FEA-Bench runner manifest, so the loop runs them like the other claude-low features (no tests).
Output: experiments/rq3-test-set/{selection.json, runner-manifest.json}.
"""
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "experiments/rq3-test-set"
SEED = 20261125


def main():
    manifest = json.loads((ROOT / "experiments/feabench-1401/runner-manifest.json").read_text())
    repo = {task["id"]: task["repo"] for task in manifest}
    used = set()
    for path in [*ROOT.glob("experiments/*/runner-manifest.json"), ROOT / ".experiments/batch-100/runner-manifest.json",
                 ROOT / "experiments/pilot.json"]:
        if path.parent.name not in ("feabench-1401", "rq3-test-set"):
            used |= {task["id"] for task in json.loads(path.read_text())}
    used |= {path.name for path in [*ROOT.glob(".experiments/*/results/*"), *ROOT.glob(".experiments/*/*/results/*")]}
    sampled = {repo[i] for i in used if i in repo}
    unsampled = sorted(set(repo.values()) - sampled)
    rng = random.Random(SEED)
    repos = sorted(rng.sample(unsampled, 9))
    chosen = [rng.choice(sorted(t["id"] for t in manifest if t["repo"] == r)) for r in repos]
    tasks = [task for task in manifest if task["id"] in chosen]
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "selection.json").write_text(json.dumps(
        {"seed": SEED, "unsampled_repositories": unsampled, "repositories": repos, "tasks": chosen}, indent=1) + "\n")
    (OUTPUT / "runner-manifest.json").write_text(json.dumps(tasks, indent=1) + "\n")
    print("\n".join(chosen))


if __name__ == "__main__":
    main()
