Effective sample size (get_ESS) for WeighedPredictive results via a shared log-weights mixin

## API contracts
- LogWeightsMixin: public mixin in pyro/infer/importance.py without constructor, reading host's log_weights: a list of floats or tensors, or one tensor.
- get_normalized_weights takes log_scale, default false. Non-empty: returns log-normalized weights when log_scale is true, otherwise normalized weights. Empty: warns "The log_weights list is empty. There is nothing to normalize." and returns None.
- get_log_normalizer takes no parameters. Non-empty: returns logsumexp of converted log_weights minus natural log of its numel. Empty: warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns None.
- get_ESS takes no parameters. Non-empty: returns a tensor, the exponential of the negated logsumexp over dimension 0 of twice the log-normalized weights. Empty: warns "The log_weights list is empty, effective sample size is zero." and returns integer 0.
- Importance and WeighedPredictiveResults inherit all three methods; WeighedPredictiveResults keeps fields samples, log_weights, guide_log_prob, model_log_prob, in order.

## Implementation constraints
- Define LogWeightsMixin before Importance, which inherits TracePosterior, then LogWeightsMixin. Move the three methods into the mixin; Importance keeps its constructor and _traces.
- Test for torch.Tensor, not list type: tensors pass unchanged; other values, including tuples and arrays, go through torch.tensor.
- get_ESS must call get_normalized_weights with log_scale true, never recomputing weights.
- Test emptiness by length, not truthiness (multi-element tensors error); check before tensor operations.
- Add no module-level ESS function or duplicate formula.
- Import List and Union from typing.
- Make WeighedPredictiveResults and _predictiveResults frozen dataclasses with equality disabled.
- In predictive.py, replace the NamedTuple import with dataclass and import LogWeightsMixin from pyro.infer.importance. importance.py must not import predictive.py.
- Format with Black, line length 88.
- Keep two blank lines before unchanged vectorized_importance_weights.

## Compatibility
- Both result classes stop being tuples: indexing, unpacking, len, and tuple equality fail; attribute access stays.

## Test requirements
- In tests/infer/test_predictive.py, test_posterior_predictive_svi_manual_guide: after the num_trials assignment, set num_samples to 10000 and pass it to the predictive call.
- In its WeighedPredictive branch, after the log_weights std assertion, assert get_ESS exceeds 0.8 times num_samples.
- Leave existing assertions unchanged.
