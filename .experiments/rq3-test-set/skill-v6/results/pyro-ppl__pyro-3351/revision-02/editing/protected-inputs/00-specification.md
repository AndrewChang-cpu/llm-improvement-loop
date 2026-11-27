Effective sample size and normalization analytics for WeighedPredictive results

## API contracts
- `LogWeightsMixin` (pyro/infer/importance.py): annotation `log_weights` is a union of a list whose elements are float or torch.Tensor, and torch.Tensor; no default.
- Emptiness test: `len(log_weights) > 0`; never test truthiness.
- Non-empty list `log_weights` converts with `torch.tensor`; a tensor `log_weights` is used as-is.
- `get_log_normalizer(self)`: no args. Non-empty: logsumexp of (log weights minus log of their element count, `numel()`), a tensor. Empty: warn "The log_weights list is empty, can not compute normalizing constant estimate."; return None.
- `get_normalized_weights(self, log_scale=False)`: non-empty: log weights minus their logsumexp; return it if log_scale, else its exp. Empty: warn "The log_weights list is empty. There is nothing to normalize."; return None.
- `get_ESS(self)`: no args. Non-empty: exp of negative logsumexp of twice `get_normalized_weights(log_scale=True)`, a tensor. Empty: warn "The log_weights list is empty, effective sample size is zero."; return integer 0, not a tensor.
- `Importance(TracePosterior, LogWeightsMixin)`: inherits the three analytics; constructor and `_traces` unchanged.
- `WeighedPredictiveResults(LogWeightsMixin)`: frozen dataclass, eq=False, replaces NamedTuple. Fields in order: samples (dict or tuple), log_weights (torch.Tensor), guide_log_prob (torch.Tensor), model_log_prob (torch.Tensor). Do not widen log_weights.
- `_predictiveResults`: frozen dataclass, eq=False, replaces NamedTuple. Fields: samples (dict), trace (Trace or list of Trace).

## Module architecture
- pyro/infer/importance.py: define `LogWeightsMixin` before `Importance`.
- pyro/infer/predictive.py: import `LogWeightsMixin` from pyro.infer.importance; `WeighedPredictiveResults` inherits it.
- pyro/infer/importance.py must not import pyro/infer/predictive.py; add no module-level helper.

## Implementation constraints
- Move the three analytics from `Importance` into `LogWeightsMixin`; `Importance` keeps no copies.
- `get_ESS` calls `self.get_normalized_weights(log_scale=True)`; do not recompute normalization.
- importance.py: add `from typing import List, Union`. predictive.py: import `dataclass`; remove the NamedTuple import.
- Format with black, line length 120; isort profile black.

## Documentation
- `LogWeightsMixin` docstring: "Mixin class to compute analytics from a ``.log_weights`` attribute."
- `get_log_normalizer` docstring, two lines: "Estimator of the normalizing constant of the target distribution." then "(mean of the unnormalized weights)".
- `get_normalized_weights` docstring: "Compute the normalized importance weights."
- `get_ESS` docstring: "Compute (Importance Sampling) Effective Sample Size (ESS)."

## Test requirements
- tests/infer/test_predictive.py, `test_posterior_predictive_svi_manual_guide`: add `num_samples = 10000` after the num_trials assignment; pass it to predictive in place of the literal.
- WeighedPredictive branch: after the log_weights std assertion, assert `get_ESS() > 0.8 * num_samples`.
- Change no other tests.
