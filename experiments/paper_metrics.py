"""Deterministic metrics for docs/paper-draft.tex from saved refinement and simplification results.

Reads only saved files (no model calls). Prints aggregate metrics as JSON and writes per-feature
rows to .experiments/paper-metrics.json.
"""
import json
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / ".experiments"
# Earlier runs come first so the features already reported in the paper keep their original data.
SOURCES = ["restart-simplification-2026-11-07/seaborn-restart", "restart-simplification-2026-11-07/sphinx-restart", "batch-100", "manual-claude-low",
           "claude-low-windows-200", "manual-claude-low-ghc", "manual-claude-low-v2"]
# Simplifications of the earliest features were run outside their experiment folders.
LEGACY_SIMPLIFICATION = {
    "mwaskom__seaborn-3063": "simplification-three-candidates-2026-11-07/seaborn-restart",
    "sphinx-doc__sphinx-11989": "simplification-three-candidates-2026-11-07/sphinx-restart",
    "scrapy__scrapy-3505": "manual-codex-medium-simplification/scrapy__scrapy-3505",
    "scrapy__scrapy-5926": "scrapy-5926-simplification-read-fix-20261108/scrapy__scrapy-5926",
}
# Held out of the analysis to test the derived guidance (RQ3).
HELD_OUT = {"Project-MONAI__MONAI-639"} | set(
    json.loads((ROOT / "experiments/rq3-test-set/selection.json").read_text())["tasks"])
LABELS = {"file_location": "File placement", "api_contract": "API contracts",
          "dependency_direction": "Dependency direction", "extension_registration": "Registration and interfaces",
          "approved_dependencies": "Approved dependencies", "architectural_fit": "Architectural fit",
          "extension_point_adherence": "Extension mechanisms", "abstraction_integrity": "Responsibility separation",
          "convention_fit": "Repository conventions", "requirement_intent": "Requirement intent"}


def read(path):
    return json.loads(path.read_text())


def words(text):
    return len(text.split())


def sections(spec):
    """Words per `## ` section, heading line excluded."""
    result, current = {}, None
    for line in spec.splitlines():
        match = re.match(r"##\s+(.*)", line)
        if match and not line.startswith("###"):
            current = match.group(1).strip()
            result[current] = 0
        elif current:
            result[current] += words(line)
    return result


def revisions(path):
    rows = []
    for folder in sorted(path.glob("revision-*")):
        verdicts = [read(p) for p in sorted(folder.glob("run-*/verdict.json"))]
        if not verdicts:
            continue
        failed = Counter(c["criterion"] for v in verdicts for c in v["criteria"] if c["passed"] is not True)
        rows.append({"revision": int(folder.name.split("-")[-1]), "judged": len(verdicts),
                     "passes": sum(v["passed"] is True for v in verdicts), "failed": dict(failed)})
    return rows


def feature(source, path):
    result, settings = read(path / "result.json"), read(path / "settings.json")
    if result["status"] not in ("converged", "non_convergent"):
        return None
    task = path.name
    specs = sorted(p for p in path.glob("revision-*/specification.md"))
    simplification = EXP / LEGACY_SIMPLIFICATION.get(task, f"{source}/simplification/{task}")
    simple = None
    if (simplification / "result.json").exists() and (simplification / "simplified-specification.md").exists():
        saved = read(simplification / "result.json")
        before = (simplification / "starting-specification.md").read_text()
        after = (simplification / "simplified-specification.md").read_text()
        simple = {"status": saved["status"], "stop_reason": saved.get("stop_reason"),
                  "before": words(before), "after": words(after), "rounds": len(saved.get("accepted_rounds") or []) if isinstance(saved.get("accepted_rounds"), list) else saved.get("accepted_rounds"),
                  "last_round": saved.get("last_round"), "sections_before": sections(before),
                  "sections_after": sections(after)}
    final = specs[-1].read_text() if specs else ""
    return {"task": task, "repo": task.rsplit("-", 1)[0], "source": source, "status": result["status"],
            "no_tests": bool(settings.get("task", {}).get("no_tests")),
            "baseline_words": words((path / "baseline.md").read_text()) if (path / "baseline.md").exists() else None,
            "final_words": words(final), "final_headings": len(sections(final)),
            "revisions": revisions(path), "simplification": simple,
            "edits": [[e.get("subsection"), e.get("operation")] for p in sorted(path.glob("revision-*/revision-edit.json"))
                      for e in read(p).get("edits", []) if isinstance(e, dict)]}


def summarize(rows):
    converged = [r for r in rows if r["status"] == "converged"]
    needed = [r["revisions"][-1]["revision"] for r in converged]
    failures = Counter()
    judged = 0
    for r in rows:
        for rev in r["revisions"]:
            judged += rev["judged"]
            failures.update(rev["failed"])
    horizon = max((rev["revision"] for r in rows for rev in r["revisions"]), default=0)
    curve = []
    for n in range(horizon + 1):
        alive = [rev for r in rows for rev in r["revisions"] if rev["revision"] == n]
        curve.append({"revision": n, "converged_pct": round(100 * sum(x <= n for x in needed) / len(rows), 1),
                      "mean_passes_in_loop": round(statistics.mean(a["passes"] for a in alive), 2) if alive else None})
    simple = [r for r in converged if r["simplification"]]
    reductions = [100 * (1 - s["after"] / s["before"]) for s in (r["simplification"] for r in simple)]
    section_stats = defaultdict(lambda: {"present": 0, "removed": 0, "before": 0, "after": 0})
    for r in simple:
        s = r["simplification"]
        for name, count in s["sections_before"].items():
            stat = section_stats[name]
            stat["present"] += 1
            stat["before"] += count
            stat["after"] += s["sections_after"].get(name, 0)
            stat["removed"] += name not in s["sections_after"]
    common = sorted(section_stats.items(), key=lambda kv: -kv[1]["present"])[:20]
    return {
        "features": len(rows), "converged": len(converged), "non_convergent": len(rows) - len(converged),
        "repos": len({r["repo"] for r in rows}), "no_tests": sum(r["no_tests"] for r in rows),
        "baseline_full_passes": sum(r["revisions"][0]["passes"] for r in rows if r["revisions"]),
        "revisions_to_converge": {"median": statistics.median(needed), "min": min(needed), "max": max(needed),
                                  "histogram": dict(sorted(Counter(needed).items()))} if needed else None,
        "implementations_judged": judged,
        "criterion_failures": {LABELS[k]: failures[k] for k in sorted(LABELS, key=lambda k: -failures[k])},
        "convergence_curve": curve,
        "edits": {"total": sum(len(r["edits"]) for r in rows),
                  "operations": dict(Counter(e[1] for r in rows for e in r["edits"])),
                  "by_heading": {h: {"edits": n, "features": sum(any(e[0] == h for e in r["edits"]) for r in rows)}
                                 for h, n in Counter(e[0] for r in rows for e in r["edits"]).most_common(12)}},
        "baseline_any_pass": sum(bool(r["revisions"]) and r["revisions"][0]["passes"] > 0 for r in rows),
        "words": {"baseline_median": statistics.median(r["baseline_words"] for r in rows if r["baseline_words"]),
                  "final_median": statistics.median(r["final_words"] for r in rows),
                  "final_headings_median": statistics.median(r["final_headings"] for r in rows)},
        "simplification": {
            "finished": len(simple), "shortened": sum(x > 0 for x in reductions),
            "reduction_pct": {"median": round(statistics.median(reductions), 1),
                              "mean": round(statistics.mean(reductions), 1)} if reductions else None,
            "stop_reasons": dict(Counter(str(r["simplification"]["stop_reason"])[:80] for r in simple)),
            "accepted_rounds": dict(sorted(Counter(r["simplification"]["rounds"] for r in simple).items())),
            "sections": {name: {**stat, "removed_pct": round(100 * stat["removed"] / stat["present"]),
                                "kept_words_pct": round(100 * stat["after"] / stat["before"]) if stat["before"] else None}
                         for name, stat in common}},
    }


def main():
    rows, seen = [], set()
    for source in SOURCES:
        for path in sorted((EXP / source / "results").glob("*/result.json")):
            if path.parent.name in seen or path.parent.name in HELD_OUT:
                continue
            row = feature(source, path.parent)
            if row:
                seen.add(row["task"])
                rows.append(row)
    (EXP / "paper-metrics.json").write_text(json.dumps(rows, indent=1) + "\n")
    report = {"all": summarize(rows), "by_source": {s: summarize([r for r in rows if r["source"] == s])["features"]
                                                    for s in SOURCES}}
    # Candidates for the held-out RQ3 feature: converged slowly and simplified over several rounds.
    report["rq3_candidates"] = [
        (r["task"], r["source"], r["revisions"][-1]["revision"], r["simplification"]["rounds"])
        for r in sorted((r for r in rows if r["status"] == "converged" and r["simplification"]),
                        key=lambda r: (-r["revisions"][-1]["revision"], -(r["simplification"]["rounds"] or 0)))[:6]]
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
