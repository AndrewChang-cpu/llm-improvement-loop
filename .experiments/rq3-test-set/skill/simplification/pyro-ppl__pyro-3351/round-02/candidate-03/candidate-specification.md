Effective sample size (get_ESS) for WeighedPredictive results via a shared log-weights mixin

## API contracts
- LogWeightsMixin: public mixin in pyro/infer/importance.py, no constructor. It reads the host's log_weights attribute, a list of floats or tensors, or a single tensor. A torch.Tensor is used unchanged; any other value (list, tuple, ndarray) goes through torch.tensor.
- get_normalized_weights takes log_scale, default false. Non-empty: returns log-normalized weights when log_scale is true, otherwise normalized weights. Empty: warns "The log_weights list is empty. There is nothing to normalize." and returns None.
- get_log_normalizer takes no parameters. Non-empty: returns logsumexp of converted log_weights minus the natural log of the converted tensor's element count. Empty: warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns None.
- get_ESS takes no parameters. Non-empty: returns a tensor equal to the exponential of the negated logsumexp over dimension 0 of twice the log-normalized weights. Empty: warns "The log_weights list is empty, effective sample size is zero." and returns integer 0.
- Importance and WeighedPredictiveResults inherit all three methods with the same return values. WeighedPredictiveResults fields stay samples, log_weights, guide_log_prob, model_log_prob, in that order.

## Implementation constraints
- Define LogWeightsMixin before Importance. Importance inherits TracePosterior, then LogWeightsMixin. Move the three methods into the mixin; Importance keeps its constructor and _traces unchanged.
- Choose conversion by testing for torch.Tensor, not list type, so tuples and arrays convert.
- get_ESS checks emptiness before any tensor operation, then gets log-normalized weights by calling get_normalized_weights with log_scale true.
- Test emptiness with a length check, not truthiness, because truth-testing a multi-element tensor raises an error.
- Add no module-level ESS function and no second copy of the formula.
- Import List and Union from typing in importance.py.
- Make WeighedPredictiveResults and _predictiveResults frozen dataclasses with equality disabled. WeighedPredictiveResults inherits LogWeightsMixin.
- In predictive.py, replace the NamedTuple import with dataclass and import LogWeightsMixin from pyro.infer.importance. importance.py must not import predictive.py.
- Format with Black, line length 88.
- Keep two blank lines between Importance and the unchanged vectorized_importance_weights function.

## Compatibility
- WeighedPredictiveResults and _predictiveResults stop being tuples: indexing, unpacking, len, and tuple equality fail; attribute access is kept.

## Test requirements
- In tests/infer/test_predictive.py, test_posterior_predictive_svi_manual_guide: after the num_trials assignment, set num_samples to 10000 and pass it to the predictive call.
- In its WeighedPredictive branch, after the log_weights std assertion, assert get_ESS is greater than 0.8 times num_samples.
- Leave all existing assertions unchanged.
