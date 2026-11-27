#!/bin/bash
# RQ3 skill arm: each feature starts from its no-skill baseline's revision 0 (batch and judgments,
# not the editor output), then the editor follows spec-skill/v4 from revision 1. Converged runs are simplified.
set -u
cd "$(dirname "$0")/../.."
B=.experiments/rq3-test-set/baseline
S=.experiments/rq3-test-set/skill
SKILL=experiments/spec-skill/v4/SKILL.md
# Wait for every baseline simplification to finish (one exit or skip line per feature).
until [ "$(grep -cE '^(exit|== skip)' $B/simplify-driver.log)" -ge 9 ]; do sleep 60; done
mkdir -p $S/results $S/tasks
for t in $(python3 -c "import json;print(' '.join(json.load(open('experiments/rq3-test-set/selection.json'))['tasks']))"); do
  if [ ! -d $S/results/$t ]; then
    mkdir -p $S/results/$t/revision-00
    cp -R $B/tasks/$t $S/tasks/
    cp -R $B/results/$t/revision-00/batch.json $B/results/$t/revision-00/specification.md $B/results/$t/revision-00/run-* $S/results/$t/revision-00/
  fi
  echo "== $t $(date)"
  python3 run_experiment.py run --backend claude --effort low --manifest experiments/rq3-test-set/runner-manifest.json \
    --output $S --task $t --editor-guidance $SKILL >> $S/run-$t.log 2>&1
  echo "exit $? $(date)"
  if python3 -c "import json,sys;sys.exit(json.load(open('$S/results/$t/result.json'))['status']!='converged')" 2>/dev/null; then
    echo "== simplify $t $(date)"
    python3 simplify_specifications.py $S/results/$t --output $S/simplification >> $S/simplify-$t.log 2>&1
    echo "exit $? $(date)"
  else
    echo "== skip simplify $t"
  fi
done
