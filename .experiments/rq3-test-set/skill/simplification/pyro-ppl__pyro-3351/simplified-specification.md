get_ESS via a shared log-weights mixin

## API contracts
- LogWeightsMixin: public constructor-less mixin in pyro/infer/importance.py, reading the host's log_weights (a list of floats or tensors, or one tensor).
- Conversion tests for torch.Tensor, not list type: tensors pass unchanged; other values (list, tuple, ndarray) go through torch.tensor.
- get_normalized_weights takes log_scale, default false. Non-empty: returns log-normalized weights if log_scale is true, else normalized weights. Empty: warns "The log_weights list is empty. There is nothing to normalize." and returns None.
- get_log_normalizer takes no parameters. Non-empty: returns logsumexp of the converted log_weights minus the natural log of the tensor's numel. Empty: warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns None.
- get_ESS takes no parameters. Non-empty: returns a tensor: exp of the negated logsumexp over dimension 0 of twice the log-normalized weights. Empty: warns "The log_weights list is empty, effective sample size is zero." and returns integer 0.
- Importance and WeighedPredictiveResults inherit all three methods. WeighedPredictiveResults fields stay samples, log_weights, guide_log_prob, model_log_prob, in that order.

## Implementation constraints
- Define LogWeightsMixin before Importance; Importance inherits TracePosterior then LogWeightsMixin. Move the three methods into the mixin; Importance keeps its constructor and _traces.
- get_ESS gets log-normalized weights by calling get_normalized_weights with log_scale true; never recompute weights inline.
- Test emptiness with a length check before any tensor operation, not truthiness, which raises on multi-element tensors.
- Add no module-level ESS function or duplicate formula.
- Import List and Union from typing in importance.py.
- Make WeighedPredictiveResults and _predictiveResults frozen dataclasses with equality disabled.
- In predictive.py, replace the NamedTuple import with dataclass and import LogWeightsMixin from pyro.infer.importance; importance.py must not import predictive.py.
- Format with Black, line length 88; keep two blank lines before unchanged vectorized_importance_weights.

## Compatibility
- WeighedPredictiveResults and _predictiveResults stop being tuples: indexing, unpacking, len, and tuple equality fail; attribute access stays.

## Test requirements
- In test_posterior_predictive_svi_manual_guide (tests/infer/test_predictive.py), after the num_trials assignment, set num_samples to 10000 and pass it to the predictive call.
- In its WeighedPredictive branch, after the log_weights std assertion, assert get_ESS exceeds 0.8 times num_samples.
- Keep existing assertions unchanged.
