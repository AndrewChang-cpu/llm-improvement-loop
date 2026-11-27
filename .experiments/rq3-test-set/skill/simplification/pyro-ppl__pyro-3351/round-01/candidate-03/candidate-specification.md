Effective sample size (get_ESS) on WeighedPredictive results through a shared log-weights mixin

## API contracts
- LogWeightsMixin: public mixin in pyro/infer/importance.py, with no constructor. It reads the host object's log_weights attribute, annotated as a list of floats or tensors, or a single tensor.
- Conversion shared by all three utilities: a torch.Tensor is used unchanged; any other value (list, tuple, ndarray) is converted with torch.tensor.
- get_normalized_weights takes log_scale, default false. Non-empty: returns log-normalized weights when log_scale is true, otherwise normalized weights. Empty: warns "The log_weights list is empty. There is nothing to normalize." and returns None.
- get_log_normalizer takes no parameters. Non-empty: returns logsumexp of the converted log_weights minus the natural log of the converted tensor's numel. Empty: warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns None.
- get_ESS takes no parameters. Non-empty: returns a tensor equal to exp of the negated logsumexp over dimension 0 of twice the log-normalized weights. Empty: warns "The log_weights list is empty, effective sample size is zero." and returns integer 0.
- Importance gets the three methods only through the mixin, with the same return values.
- WeighedPredictiveResults gets the three methods through the mixin. Its fields stay samples, log_weights, guide_log_prob, model_log_prob, in that order.

## Implementation constraints
- Define LogWeightsMixin before Importance in importance.py; Importance inherits TracePosterior, then LogWeightsMixin.
- Move get_log_normalizer, get_normalized_weights and get_ESS from Importance into the mixin. Importance keeps its constructor and _traces.
- Choose the conversion by testing for torch.Tensor, not by list type.
- get_ESS gets its log-normalized weights by calling get_normalized_weights with log_scale true; do not compute weights inline.
- Check emptiness by a length greater than zero, before any tensor operation. Do not use truthiness, since truth-testing a multi-element tensor raises an error.
- Add no module-level ESS function and no second copy of the formula.
- Import List and Union from typing in importance.py for the log_weights annotation.
- Make WeighedPredictiveResults a frozen dataclass with equality disabled that inherits LogWeightsMixin. Make _predictiveResults a frozen dataclass with equality disabled.
- In predictive.py, replace the NamedTuple import with dataclass, and import LogWeightsMixin from pyro.infer.importance.
- Format with Black, line length 88 (the Makefile lint target runs black --check).
- Keep two blank lines between Importance and the module-level function vectorized_importance_weights.

## Module architecture
- pyro/infer/importance.py: LogWeightsMixin, then Importance inheriting it.
- pyro/infer/predictive.py: imports LogWeightsMixin and defines the two dataclass result types.
- pyro/infer/importance.py must not import pyro/infer/predictive.py.

## Compatibility
- WeighedPredictiveResults and _predictiveResults stop being tuples: tuple indexing, unpacking, len and tuple equality fail; attribute access remains.

## Test requirements
- In tests/infer/test_predictive.py, function test_posterior_predictive_svi_manual_guide: after the num_trials assignment, set num_samples to 10000 and pass num_samples to the predictive call instead of the literal.
- In its WeighedPredictive branch, after the log_weights std assertion, assert the get_ESS result is greater than 0.8 times num_samples.
- Leave all existing assertions unchanged.
