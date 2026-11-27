Effective sample size (get_ESS) on WeighedPredictive results through a shared log-weights mixin

## API contracts
- LogWeightsMixin: new public mixin class in pyro/infer/importance.py, defined before Importance, with no constructor. It reads the host object's log_weights attribute.
- The log_weights annotation on LogWeightsMixin is a union of two forms: a list whose elements are each either a float or a torch.Tensor, or a single torch.Tensor. A list element may therefore be a float or a tensor.
- Runtime log_weights is a list of floats or tensors, or a single tensor. A list is converted with torch.tensor; a tensor is used unchanged.
- get_normalized_weights takes one parameter, log_scale, defaulting to false. Non-empty: returns log-normalized weights when log_scale is true, else normalized weights. Empty: warns "The log_weights list is empty. There is nothing to normalize." and returns None.
- get_log_normalizer takes no parameters. Non-empty: returns logsumexp of log_weights minus the log of the element count (numel) of the converted tensor, not num_samples. Empty: warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns None.
- get_ESS takes no parameters. Non-empty: returns, as a tensor, the exponential of the negative logsumexp of twice the log-normalized weights, over dimension 0. Empty: warns "The log_weights list is empty, effective sample size is zero." and returns the integer 0.
- Importance gets get_ESS, get_normalized_weights and get_log_normalizer only through the mixin, with the same return values.
- WeighedPredictiveResults gets the three methods through the mixin. Its fields stay samples, log_weights, guide_log_prob, model_log_prob, in that order.

## Implementation constraints
- Define LogWeightsMixin in pyro/infer/importance.py before Importance; Importance inherits TracePosterior, then LogWeightsMixin.
- Move get_log_normalizer, get_normalized_weights and get_ESS from Importance into the mixin; Importance keeps its constructor and _traces unchanged.
- get_ESS obtains its log-normalized weights by calling get_normalized_weights with log_scale true; do not compute weights inline.
- Test emptiness with a length-greater-than-zero check, not truthiness; truth-testing a multi-element tensor raises an error.
- Add no module-level ESS function and no second copy of the formula.
- Import List and Union from typing in importance.py for the log_weights annotation on the mixin. mypy checks pyro, so the annotation must match what Importance stores (tensors).
- Make WeighedPredictiveResults a frozen dataclass with equality disabled that inherits LogWeightsMixin; a NamedTuple cannot take the mixin as a base.
- Make the private _predictiveResults a frozen dataclass with equality disabled.
- In predictive.py, replace the NamedTuple import with dataclass; import LogWeightsMixin from pyro.infer.importance.
- Format with Black, default line length 88; the Makefile lint target runs black --check on the package and tests.
- Keep two blank lines between the end of Importance and the module-level function vectorized_importance_weights; one blank line fails black --check.

## Module architecture
- pyro/infer/importance.py: LogWeightsMixin, then Importance inheriting it. vectorized_importance_weights is unchanged.
- pyro/infer/predictive.py: imports LogWeightsMixin from pyro.infer.importance; defines the two dataclass result types.
- pyro/infer/importance.py must not import pyro/infer/predictive.py.
- tests/infer/test_predictive.py: see Test requirements.

## Workflows
- get_ESS checks emptiness before any tensor operation, so empty input never reaches logsumexp.

## Compatibility
- WeighedPredictiveResults and _predictiveResults stop being tuples: tuple indexing, unpacking, len, and tuple equality no longer work; attribute access is kept.

## Test requirements
- In test_posterior_predictive_svi_manual_guide, set a local variable num_samples to 10000 after the num_trials assignment, and pass num_samples to the predictive call.
- In the WeighedPredictive branch, after the log_weights std assertion, assert that the get_ESS() result is greater than 0.8 times num_samples.
- Leave all existing assertions unchanged.
