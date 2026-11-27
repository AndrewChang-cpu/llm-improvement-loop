#!/bin/bash
# RQ3 skill run for one feature: copy revision 0 (batch and judgments) from an existing run, refine with
# the editor following SKILL, then simplify if converged. Never overwrites existing results.
# Usage: run-feature.sh SKILL OUTPUT MANIFEST TASK SOURCE_RESULTS [SOURCE_TASKS]
set -u
cd "$(dirname "$0")/../.."
SKILL=$1; S=$2; MANIFEST=$3; t=$4; SRC=$5; SRCTASKS=${6:-}
mkdir -p $S/results $S/tasks
if [ ! -d $S/results/$t ]; then
  mkdir -p $S/results/$t/revision-00
  [ -n "$SRCTASKS" ] && [ ! -d $S/tasks/$t ] && cp -R $SRCTASKS/$t $S/tasks/
  cp -R $SRC/$t/revision-00/batch.json $SRC/$t/revision-00/specification.md $SRC/$t/revision-00/run-* $S/results/$t/revision-00/
fi
echo "== $t $(date)"
python3 run_experiment.py run --backend claude --effort low --manifest $MANIFEST \
  --output $S --task $t --editor-guidance $SKILL >> $S/run-$t.log 2>&1
echo "exit $? $(date)"
if python3 -c "import json,sys;sys.exit(json.load(open('$S/results/$t/result.json'))['status']!='converged')" 2>/dev/null; then
  echo "== simplify $t $(date)"
  python3 simplify_specifications.py $S/results/$t --output $S/simplification >> $S/simplify-$t.log 2>&1
  echo "exit $? $(date)"
else
  echo "== skip simplify $t"
fi
