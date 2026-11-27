Effective sample size and normalization analytics for WeighedPredictive results

## API contracts
- `LogWeightsMixin` in pyro/infer/importance.py: `log_weights` is a Union of a List of (float or torch.Tensor) and torch.Tensor; no default. A torch.Tensor is used as-is; other values convert with torch.tensor.
- Emptiness: test `len(log_weights) > 0`; never test truthiness.
- `get_log_normalizer`: no parameters. Non-empty: logsumexp over dimension 0 of (log weights minus log of the element count, numel()); returns a tensor. Empty: warn "The log_weights list is empty, can not compute normalizing constant estimate."; return None.
- `get_normalized_weights(log_scale=False)`: no other parameters. Non-empty: subtract logsumexp over dimension 0 from log weights; return these if log_scale, else their exp. Empty: warn "The log_weights list is empty. There is nothing to normalize."; return None.
- `get_ESS`: no parameters. Non-empty: exp of negated logsumexp over dimension 0 of twice the log_scale True output of get_normalized_weights, without recomputing normalization; returns a tensor. Empty: warn "The log_weights list is empty, effective sample size is zero."; return integer 0.
- `Importance`: bases TracePosterior, then LogWeightsMixin; inherits the three analytics; constructor and `_traces` unchanged.
- `WeighedPredictiveResults`: derives from LogWeightsMixin; frozen dataclass, eq=False; replaces NamedTuple. Fields in order: samples (dict or tuple), log_weights, guide_log_prob, model_log_prob (all torch.Tensor).
- `_predictiveResults`: frozen dataclass, eq=False; replaces NamedTuple. Fields: samples (dict), trace (Trace or list of Trace).

## Module architecture
- pyro/infer/importance.py: define LogWeightsMixin before Importance; add no module-level helper; do not import from predictive.py.
- pyro/infer/predictive.py: import LogWeightsMixin from pyro.infer.importance.

## Implementation constraints
- Move the three analytics into LogWeightsMixin, leaving no copies in Importance.
- importance.py imports List and Union from typing. predictive.py imports dataclass and drops the NamedTuple import.
- Format with black at line length 88 (not ruff's 120); isort profile black.
- Parenthesize any conditional expression exceeding 88 columns, one clause per line.

## Documentation
- `LogWeightsMixin` docstring: "Mixin class to compute analytics from a ``.log_weights`` attribute."
- `get_log_normalizer` docstring, two lines: "Estimator of the normalizing constant of the target distribution." then "(mean of the unnormalized weights)".
- `get_normalized_weights` docstring: "Compute the normalized importance weights."
- `get_ESS` docstring: "Compute (Importance Sampling) Effective Sample Size (ESS)."

## Test requirements
- tests/infer/test_predictive.py, test_posterior_predictive_svi_manual_guide: after the num_trials assignment, define num_samples as 10000 and pass it to predictive instead of the literal.
- WeighedPredictive branch: after the log_weights std assertion, assert get_ESS() is greater than 0.8 times num_samples.
- Change no other tests.
