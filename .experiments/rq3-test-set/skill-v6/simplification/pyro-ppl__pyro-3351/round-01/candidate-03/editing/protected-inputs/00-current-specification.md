Effective sample size and normalization analytics for WeighedPredictive results

## API contracts
- `LogWeightsMixin` in pyro/infer/importance.py: `log_weights` annotation is Union of List of (float or torch.Tensor) and torch.Tensor; no default value.
- Emptiness test: length of `log_weights` greater than 0; never test truthiness.
- Tensor test: a torch.Tensor `log_weights` is used as-is; any other value converts with torch.tensor.
- `get_log_normalizer`: no parameters. Non-empty: logsumexp over dimension 0 of (log weights minus log of their element count, numel()); returns a tensor. Empty: warn "The log_weights list is empty, can not compute normalizing constant estimate."; return None.
- `get_normalized_weights`: parameter log_scale, default False; no other parameters. Non-empty: log weights minus their logsumexp over dimension 0; return them if log_scale, else their exp. Empty: warn "The log_weights list is empty. There is nothing to normalize."; return None.
- `get_ESS`: no parameters. Non-empty: exp of negated logsumexp over dimension 0 of twice the result of get_normalized_weights with log_scale True; returns a tensor. Empty: warn "The log_weights list is empty, effective sample size is zero."; return integer 0, not a tensor.
- `Importance`: bases TracePosterior, then LogWeightsMixin; inherits the three analytics; constructor and `_traces` unchanged.
- `WeighedPredictiveResults`: derives from LogWeightsMixin; frozen dataclass, eq=False; replaces NamedTuple. Fields in order: samples (dict or tuple), log_weights (torch.Tensor), guide_log_prob (torch.Tensor), model_log_prob (torch.Tensor).
- `_predictiveResults`: frozen dataclass, eq=False; replaces NamedTuple. Fields: samples (dict), trace (Trace or list of Trace).

## Module architecture
- pyro/infer/importance.py: define LogWeightsMixin before Importance; add no module-level helper; import nothing from predictive.py.
- pyro/infer/predictive.py: import LogWeightsMixin from pyro.infer.importance; WeighedPredictiveResults derives from it.

## Implementation constraints
- Move the three analytics from Importance into LogWeightsMixin; Importance keeps no copies.
- get_ESS takes normalized log weights from get_normalized_weights with log_scale True; do not recompute normalization.
- importance.py: import List and Union from typing. predictive.py: import dataclass from dataclasses; remove the NamedTuple import.
- Format with black at default line length 88; pyproject sets 120 only for ruff, so 120 does not apply to black.
- Wrap any conditional expression that exceeds 88 columns in parentheses, one clause per line.
- isort profile black.

## Documentation
- `LogWeightsMixin` docstring: "Mixin class to compute analytics from a ``.log_weights`` attribute."
- `get_log_normalizer` docstring, two lines: "Estimator of the normalizing constant of the target distribution." then "(mean of the unnormalized weights)".
- `get_normalized_weights` docstring: "Compute the normalized importance weights."
- `get_ESS` docstring: "Compute (Importance Sampling) Effective Sample Size (ESS)."

## Test requirements
- tests/infer/test_predictive.py, test_posterior_predictive_svi_manual_guide: after the num_trials assignment, define a local num_samples with value 10000; pass it as the num_samples argument of predictive in place of the literal.
- WeighedPredictive branch: after the log_weights std assertion, assert the get_ESS() result is greater than 0.8 times num_samples.
- Change no other tests.
