#!/bin/bash
# One feature of the RQ3 v4 skill arm (same steps as run-skill.sh), so features can run in parallel.
# Rerunning resumes from saved results.
set -u
cd "$(dirname "$0")/../.."
B=.experiments/rq3-test-set/baseline
S=.experiments/rq3-test-set/skill
t=$1
# Wait for a run of this feature that an earlier driver started.
while pgrep -f "run_experiment.py run .*--output $S --task $t " >/dev/null; do sleep 30; done
if [ ! -d $S/results/$t ]; then
  mkdir -p $S/results/$t/revision-00 $S/tasks
  cp -R $B/tasks/$t $S/tasks/
  cp -R $B/results/$t/revision-00/batch.json $B/results/$t/revision-00/specification.md $B/results/$t/revision-00/run-* $S/results/$t/revision-00/
fi
echo "== $t $(date)"
python3 run_experiment.py run --backend claude --effort low --manifest experiments/rq3-test-set/runner-manifest.json \
  --output $S --task $t --editor-guidance experiments/spec-skill/v4/SKILL.md >> $S/run-$t.log 2>&1
echo "exit $? $t $(date)"
if python3 -c "import json,sys;sys.exit(json.load(open('$S/results/$t/result.json'))['status']!='converged')" 2>/dev/null; then
  echo "== simplify $t $(date)"
  python3 simplify_specifications.py $S/results/$t --output $S/simplification >> $S/simplify-$t.log 2>&1
  echo "exit $? simplify $t $(date)"
fi
