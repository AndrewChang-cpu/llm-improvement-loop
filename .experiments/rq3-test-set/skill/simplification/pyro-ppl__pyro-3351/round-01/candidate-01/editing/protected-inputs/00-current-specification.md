Effective sample size (get_ESS) on WeighedPredictive results through a shared log-weights mixin

## API contracts
- LogWeightsMixin: public mixin class in pyro/infer/importance.py, defined with no constructor. It reads the host object's log_weights attribute.
- LogWeightsMixin.log_weights annotation: a list of floats or tensors, or a single tensor.
- Shared conversion for all three utilities: a torch.Tensor is used unchanged; any other value, such as a list, tuple, or ndarray, is converted with torch.tensor.
- get_normalized_weights takes one parameter, log_scale, defaulting to false. Non-empty: returns log-normalized weights when log_scale is true, otherwise normalized weights. Empty: warns "The log_weights list is empty. There is nothing to normalize." and returns None.
- get_log_normalizer takes no parameters. Non-empty: returns logsumexp of the converted log_weights minus the natural log of the element count (numel) of the converted tensor. Empty: warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns None.
- get_ESS takes no parameters. Non-empty: returns, as a tensor, the exponential of the negated logsumexp over dimension 0 of twice the log-normalized weights. Empty: warns "The log_weights list is empty, effective sample size is zero." and returns integer 0.
- Importance gets get_ESS, get_normalized_weights and get_log_normalizer only through the mixin, with the same return values.
- WeighedPredictiveResults gets the three methods through the mixin. Its fields stay samples, log_weights, guide_log_prob, model_log_prob, in that order.

## Implementation constraints
- Define LogWeightsMixin in pyro/infer/importance.py before Importance; Importance inherits TracePosterior, then LogWeightsMixin.
- Move get_log_normalizer, get_normalized_weights and get_ESS from Importance into the mixin; Importance keeps its constructor and _traces unchanged.
- Choose between the tensor and the other-value conversion by testing for torch.Tensor. Do not branch on list type, which leaves tuples and arrays unconverted.
- get_ESS obtains its log-normalized weights by calling get_normalized_weights with log_scale true; do not compute weights inline.
- Test emptiness with a length-greater-than-zero check, not truthiness; truth-testing a multi-element tensor raises an error.
- Add no module-level ESS function and no second copy of the formula.
- Import List and Union from typing in importance.py for the log_weights annotation. Importance stores a list and WeighedPredictiveResults stores a tensor; the annotation covers both.
- Make WeighedPredictiveResults a frozen dataclass with equality disabled that inherits LogWeightsMixin.
- Make _predictiveResults a frozen dataclass with equality disabled.
- In predictive.py, replace the NamedTuple import with dataclass, and import LogWeightsMixin from pyro.infer.importance.
- Format with Black, default line length 88; the Makefile lint target runs black --check.
- Keep two blank lines between the end of Importance and the module-level function vectorized_importance_weights.

## Module architecture
- pyro/infer/importance.py: LogWeightsMixin, then Importance inheriting it; vectorized_importance_weights is unchanged.
- pyro/infer/predictive.py: imports LogWeightsMixin; defines the two dataclass result types.
- pyro/infer/importance.py must not import pyro/infer/predictive.py.

## Workflows
- get_ESS checks emptiness before any tensor operation, so empty input never reaches logsumexp.

## Compatibility
- WeighedPredictiveResults and _predictiveResults stop being tuples: tuple indexing, unpacking, len, and tuple equality no longer work; attribute access is kept.

## Test requirements
- In tests/infer/test_predictive.py, function test_posterior_predictive_svi_manual_guide: after the num_trials assignment, set num_samples to 10000, and pass num_samples to the predictive call in place of the literal.
- In its WeighedPredictive branch, after the log_weights std assertion, assert that the get_ESS result is greater than 0.8 times num_samples.
- Leave all existing assertions unchanged.
