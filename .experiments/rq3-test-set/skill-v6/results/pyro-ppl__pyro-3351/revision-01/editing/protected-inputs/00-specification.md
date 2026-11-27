Effective sample size and normalization analytics for WeighedPredictive results

## API contracts
- `LogWeightsMixin` in pyro/infer/importance.py: class annotation `log_weights` as a list of floats or tensors, or a tensor; no default value.
- Emptiness: `log_weights` is empty when its length is zero. Never test truthiness; a multi-element tensor raises.
- Non-empty list `log_weights` is converted with `torch.tensor`; a tensor `log_weights` is used as-is.
- `get_log_normalizer(self)`: no arguments. Non-empty: logsumexp of (log weights minus log of their element count), a tensor. Empty: warn "The log_weights list is empty, can not compute normalizing constant estimate."; return None.
- `get_normalized_weights(self, log_scale=False)`: non-empty: log weights minus their logsumexp; return that if log_scale, else its exp. Empty: warn "The log_weights list is empty. There is nothing to normalize."; return None.
- `get_ESS(self)`: no arguments. Non-empty: exp of negative logsumexp of twice `get_normalized_weights(log_scale=True)`, a tensor. Empty: warn "The log_weights list is empty, effective sample size is zero."; return integer 0, not a tensor.
- `Importance(TracePosterior, LogWeightsMixin)`: inherits the three analytics. Constructor and `_traces` unchanged. `get_log_normalizer` divides by weight count, not `num_samples`.
- `WeighedPredictiveResults(LogWeightsMixin)`: frozen dataclass, eq=False. Fields in order: samples, log_weights, guide_log_prob, model_log_prob. Not a NamedTuple.
- `_predictiveResults`: frozen dataclass, eq=False, fields samples and trace. Not a NamedTuple.

## Module architecture
- pyro/infer/importance.py: define `LogWeightsMixin` before `Importance`.
- pyro/infer/predictive.py: import `LogWeightsMixin` from pyro.infer.importance; `WeighedPredictiveResults` inherits it.
- pyro/infer/importance.py must not import pyro/infer/predictive.py.
- Add no module-level helper function; all analytics are `LogWeightsMixin` methods.

## Implementation constraints
- Move `get_log_normalizer`, `get_normalized_weights`, `get_ESS` from `Importance` into `LogWeightsMixin`; `Importance` keeps no copies.
- `get_ESS` calls `self.get_normalized_weights(log_scale=True)`; do not recompute the normalization.
- importance.py: add `from typing import List, Union`. predictive.py: import `dataclass` from dataclasses; remove the NamedTuple import.
- Format with black at line length 120; isort profile black.

## Documentation
- `LogWeightsMixin` docstring: "Mixin class to compute analytics from a ``.log_weights`` attribute."
- `get_log_normalizer` docstring, two lines: "Estimator of the normalizing constant of the target distribution." then "(mean of the unnormalized weights)".
- `get_normalized_weights` docstring: "Compute the normalized importance weights."
- `get_ESS` docstring: "Compute (Importance Sampling) Effective Sample Size (ESS)."

## Test requirements
- tests/infer/test_predictive.py, `test_posterior_predictive_svi_manual_guide`: set `num_samples = 10000` in the test body; pass it to predictive in place of the literal.
- In the WeighedPredictive branch, after the log_weights std assertion: assert the value of `get_ESS()` is greater than 0.8 times `num_samples`.
- Change no other tests.
