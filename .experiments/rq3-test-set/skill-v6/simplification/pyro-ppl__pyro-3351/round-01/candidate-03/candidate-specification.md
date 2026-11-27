Effective sample size analytics for WeighedPredictive results

## API contracts
- `LogWeightsMixin`: `log_weights` is a List of float or torch.Tensor, or a torch.Tensor; no default.
- Emptiness tests length greater than 0, never truthiness. A torch.Tensor `log_weights` is used as-is; other values convert with torch.tensor.
- `get_log_normalizer`: no parameters. Non-empty: logsumexp over dimension 0 of (log weights minus log of their element count, numel()); returns a tensor. Empty: warn "The log_weights list is empty, can not compute normalizing constant estimate."; return None.
- `get_normalized_weights`: parameter log_scale, default False. Non-empty: log weights minus their logsumexp over dimension 0; return them if log_scale, else their exp. Empty: warn "The log_weights list is empty. There is nothing to normalize."; return None.
- `get_ESS`: no parameters. Non-empty: exp of negated logsumexp over dimension 0 of twice the get_normalized_weights result with log_scale True; returns a tensor. Empty: warn "The log_weights list is empty, effective sample size is zero."; return integer 0.
- `Importance`: bases TracePosterior then LogWeightsMixin, inheriting the three analytics; constructor and `_traces` unchanged.
- `WeighedPredictiveResults`: derives from LogWeightsMixin; frozen dataclass, eq=False; replaces NamedTuple. Fields: samples (dict or tuple), log_weights, guide_log_prob, model_log_prob (each torch.Tensor).
- `_predictiveResults`: frozen dataclass, eq=False; replaces NamedTuple. Fields: samples (dict), trace (Trace or list of Trace).

## Module architecture
- importance.py: define LogWeightsMixin before Importance; no module-level helper; no import from predictive.py.
- predictive.py: import LogWeightsMixin from pyro.infer.importance.

## Implementation constraints
- Move the three analytics from Importance into LogWeightsMixin; Importance keeps no copies.
- get_ESS takes normalized log weights from get_normalized_weights with log_scale True; do not renormalize.
- importance.py imports List and Union from typing. predictive.py imports dataclass and drops the NamedTuple import.
- Format with black at line length 88 (not ruff's 120). Parenthesize conditional expressions over 88 columns, one clause per line. isort profile black.

## Documentation
- `LogWeightsMixin` docstring: "Mixin class to compute analytics from a ``.log_weights`` attribute."
- `get_log_normalizer` docstring, two lines: "Estimator of the normalizing constant of the target distribution." then "(mean of the unnormalized weights)".
- `get_normalized_weights` docstring: "Compute the normalized importance weights."
- `get_ESS` docstring: "Compute (Importance Sampling) Effective Sample Size (ESS)."

## Test requirements
- tests/infer/test_predictive.py, test_posterior_predictive_svi_manual_guide: after the num_trials assignment, define local num_samples = 10000; pass it to predictive instead of the literal.
- WeighedPredictive branch: after the log_weights std assertion, assert get_ESS() exceeds 0.8 times num_samples.
- Change no other tests.
