Shared LogWeightsMixin for get_ESS

## API contracts
- LogWeightsMixin: public constructor-less mixin in pyro/infer/importance.py, reading the host's log_weights (list of floats or tensors, or one tensor).
- Instances of torch.Tensor pass unchanged; other values (list, tuple, ndarray) go through torch.tensor.
- get_normalized_weights takes log_scale, default false. Non-empty: returns log-normalized weights if log_scale is true, else normalized weights. Empty: warns "The log_weights list is empty. There is nothing to normalize." and returns None.
- get_log_normalizer takes no parameters. Non-empty: returns logsumexp of the converted log_weights minus the natural log of its numel. Empty: warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns None.
- get_ESS takes no parameters. Non-empty: returns a tensor: exp of the negated logsumexp over dimension 0 of twice the log-normalized weights. Empty: warns "The log_weights list is empty, effective sample size is zero." and returns integer 0.
- Importance and WeighedPredictiveResults inherit all three methods. WeighedPredictiveResults keeps fields samples, log_weights, guide_log_prob, model_log_prob, in order.

## Implementation constraints
- Importance inherits TracePosterior then LogWeightsMixin, defined before it. Move the three methods into the mixin; Importance keeps its constructor and _traces.
- get_ESS calls get_normalized_weights with log_scale true; never recompute weights inline.
- Test emptiness by length, not truthiness.
- Add no module-level ESS function or duplicate formula.
- Import List and Union from typing in importance.py.
- Make WeighedPredictiveResults and _predictiveResults frozen dataclasses with equality disabled.
- In predictive.py, swap NamedTuple for dataclass and import LogWeightsMixin from pyro.infer.importance; importance.py must not import predictive.py.
- Format with Black at line length 88; keep two blank lines before vectorized_importance_weights.

## Compatibility
- WeighedPredictiveResults and _predictiveResults lose tuple behavior (indexing, unpacking, len, tuple equality); attribute access stays.

## Test requirements
- Set num_samples to 10000 after num_trials, passing it to the predictive call in test_posterior_predictive_svi_manual_guide (tests/infer/test_predictive.py).
- After the log_weights std assertion in its WeighedPredictive branch, assert get_ESS exceeds 0.8 times num_samples.
