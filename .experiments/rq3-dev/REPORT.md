# RQ3 skill refinement report (task_05e3275ca66d)

Chosen version: experiments/spec-skill/v6/SKILL.md. Tables: `python3 experiments/rq3_compare_versions.py v6` (writes .experiments/rq3-versions.json).

## Dev results (rev / converged words / simplified words / accepted rounds)
| Feature | baseline | v4 | v5 | v6 | v7 | v11 |
|---|---|---|---|---|---|---|
| MONAI-639 | 5/1887/603/8 | 1/604/604/0 | 6/881/881/0 | 2/511/511/0 | 1/499/306/4 | 3/568/334/4 |
| lm-eval-1566 | 1/1269/216/12 | - | 2/480/480/0 | 2/294/294/0 | 3/371/294/1 | 1/297/230/2 |
| textual-1605 | 2/1360/129/15 | - | 1/293/138/5 | 1/282/220/2 | 2/312/162/4 | 1/194/60/8 |
| astropy-13094 | 2/1561/159/15 | - | - | 1/387/85/10* | - | 2/298/85/10* |

*The simplification editor returned "blocked" at round 11 (it could not reach the 10–30% band at about 85 words), so the script raised and wrote no result.json; the counts come from round-*/round.json.
v8 was dropped (partial MONAI run), v9 paused (partial MONAI), v10 stopped on lm-eval at revision 7 (9/10 for revisions 1–6 because judges failed the intended `type=dict` quirk).

## Test set (held-out features with complete v4 data)
| Feature | baseline | v4 | v6 |
|---|---|---|---|
| powertools-5588 | 4/2736/2182/1 | 3/966/966/0 | 2/679/598/1 |
| bioregistry-1193 | 4/2333/2333/0 | 2/1190/843/3 | 3/1079/858/2* |
| docker-py-3026 | 1/960/210/9 | 1/329/200/3 | 2/268/40/13 |
| minio-py-982 | 2/2215/1822/1 | 1/911/606/3 | 2/643/442/3 |
| prompt-toolkit-1365 | 2/1726/1424/1 | 2/715/440/3 | 2/472/472/0 |
| pyro-3351 | 3/1200/473/6 | 4/541/354/3 | 3/450/450/0 |
| Total accepted rounds | 18 | 15 | 19 |

*Blocked at round 3, the same way as astropy; the compare script prints "-" because there is no result.json.

The goal of 0 rounds was not met. v6 got 0 rounds on 2 of 6 features (v4: 1 of 6) and converged shorter on all 6, but docker-py's 13 rounds give it more rounds in total than v4. Simplified size did not regress overall: v6 is shorter than v4 on 3 features and longer on 3.

## Decisions
- I ranked versions by accepted rounds, then simplified words, then revisions. v6 had the fewest dev rounds (12 vs 24 or more for v11), so I chose it.
- I stopped v10 on lm-eval at revision 7 and built v11 with a stronger rule for intended quirks. v11 was faster to converge but lost on rounds.
- I did not resume the blocked simplifications (astropy for v6 and v11, bioregistry for v6). The blocked editor reply is saved, so resuming would stop again at the same point. Their counts come from the round.json files, with no judgments edited.
- Runs went one at a time (concurrency 1). Revision 0 was copied from each feature's no-skill run.

## Files
- Skills: experiments/spec-skill/v5 through v11 (SKILL.md each).
- Comparison script: experiments/rq3_compare_versions.py.
- Run scripts: .experiments/rq3-dev/{run-feature.sh,queue.sh,after-slot.sh,jobs*.txt}.
- Data: .experiments/rq3-dev/v5..v11/ and .experiments/rq3-test-set/skill-v6/.
- Output: .experiments/rq3-versions.json and this report.
- Nothing was committed or pushed.

## Disclosures
- MONAI-639 partly shaped v2–v7. v6 and v7 were shaped by the dev specs' text, before the training-only rule; that rule was later relaxed to allow dev results. The text of held-out test features was never read.
- Two v6 driver logs (lm-eval and textual) were overwritten when the queue restarted; the run data was not affected.
- v8 was dropped, v9 paused and v10 stopped, each with partial data.
- Zero rounds is noisy and probably not fully reachable:
  - judges vary between runs;
  - quirk explanations are load-bearing and cannot be cut;
  - some features still pass 10/10 at about 40–85 words (docker-py, astropy), so the simplifier keeps cutting no matter how lean the spec starts.
- The script stops whenever the simplification editor reports "blocked", so the blocked runs' rounds are lower bounds. compare_versions prints "-" for them.
