Effective sample size on WeighedPredictive results via a shared log-weights mixin

## API contracts
- LogWeightsMixin: public mixin in pyro/infer/importance.py with no constructor. It reads the host's log_weights attribute, a list of floats or tensors, or a single tensor.
- Shared conversion: a torch.Tensor is used unchanged; any other value (list, tuple, ndarray) is converted with torch.tensor.
- get_normalized_weights takes log_scale, defaulting to false. Non-empty: returns log-normalized weights when true, otherwise normalized weights. Empty: warns "The log_weights list is empty. There is nothing to normalize." and returns None.
- get_log_normalizer takes no parameters. Non-empty: returns logsumexp of converted log_weights minus the natural log of the converted tensor's element count. Empty: warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns None.
- get_ESS takes no parameters. Non-empty: returns, as a tensor, the exponential of the negated logsumexp over dimension 0 of twice the log-normalized weights. Empty: warns "The log_weights list is empty, effective sample size is zero." and returns integer 0.
- Importance gets all three methods only through the mixin, with the same return values.
- WeighedPredictiveResults gets the three methods through the mixin. Its fields stay samples, log_weights, guide_log_prob, model_log_prob, in that order.

## Implementation constraints
- Define LogWeightsMixin in importance.py before Importance. Importance inherits TracePosterior, then LogWeightsMixin.
- Move get_log_normalizer, get_normalized_weights and get_ESS from Importance into the mixin. Importance keeps its constructor and _traces unchanged.
- Choose conversion by testing for torch.Tensor, not list type; list-type checks leave tuples and arrays unconverted.
- get_ESS gets its log-normalized weights by calling get_normalized_weights with log_scale true; do not compute weights inline.
- Test emptiness with a length check greater than zero, not truthiness; truth-testing a multi-element tensor raises an error.
- Add no module-level ESS function and no second copy of the formula.
- Import List and Union from typing in importance.py for the annotation, which covers both a list (Importance) and a tensor (WeighedPredictiveResults).
- Make WeighedPredictiveResults and _predictiveResults frozen dataclasses with equality disabled; WeighedPredictiveResults also inherits LogWeightsMixin.
- In predictive.py, replace the NamedTuple import with dataclass, and import LogWeightsMixin from pyro.infer.importance.
- Format with Black at default line length 88; the Makefile lint target runs black --check.
- Keep two blank lines between Importance and the module-level function vectorized_importance_weights.

## Module architecture
- importance.py: LogWeightsMixin, then Importance inheriting it; vectorized_importance_weights unchanged.
- predictive.py imports LogWeightsMixin and defines the two dataclass result types.
- importance.py must not import predictive.py.

## Workflows
- get_ESS checks emptiness before any tensor operation, so empty input never reaches logsumexp.

## Compatibility
- WeighedPredictiveResults and _predictiveResults stop being tuples: tuple indexing, unpacking, len, and tuple equality no longer work; attribute access is kept.

## Test requirements
- In tests/infer/test_predictive.py, function test_posterior_predictive_svi_manual_guide: after the num_trials assignment, set num_samples to 10000 and pass num_samples to the predictive call in place of the literal.
- In its WeighedPredictive branch, after the log_weights std assertion, assert get_ESS result is greater than 0.8 times num_samples.
- Leave existing assertions unchanged.
