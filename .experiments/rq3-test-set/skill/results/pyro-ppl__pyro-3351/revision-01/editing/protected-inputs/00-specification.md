Add effective sample size (get_ESS) to WeighedPredictive results through a shared log-weights mixin

## API contracts
- LogWeightsMixin: new public mixin class in pyro/infer/importance.py with no constructor; it reads the host object's log_weights attribute.
- log_weights may be a list of floats or tensors, or a single tensor; a non-tensor list is converted with torch.tensor, a tensor is used as is.
- get_normalized_weights(log_scale=False): when non-empty, returns log-normalized weights if log_scale is true, else normalized weights. When empty, warns "The log_weights list is empty. There is nothing to normalize." and returns None.
- get_log_normalizer(): when non-empty, returns logsumexp of log_weights minus log of the element count, not num_samples. When empty, warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns None.
- get_ESS(): takes no parameters and returns a tensor when non-empty: exp of the negative logsumexp of twice the log-normalized weights.
- get_ESS() when empty: warns "The log_weights list is empty, effective sample size is zero." and returns the integer 0. Never returns inf.
- Importance.get_ESS: no longer defined on Importance; inherited from the mixin with the same return values.
- WeighedPredictiveResults: has get_ESS, get_normalized_weights and get_log_normalizer through the mixin. Fields stay samples, log_weights, guide_log_prob, model_log_prob, in that order.

## Implementation constraints
- Define LogWeightsMixin in pyro/infer/importance.py before Importance. Importance inherits from TracePosterior, then LogWeightsMixin.
- Move get_log_normalizer, get_normalized_weights and get_ESS from Importance into the mixin. Importance keeps its constructor and _traces unchanged.
- get_ESS computes its formula from self.get_normalized_weights(log_scale=True); do not compute weights inline.
- Test emptiness with a length-greater-than-zero check, not truthiness: truth-testing a multi-element tensor raises an error.
- Add no module-level ESS function and no second copy of the formula.
- Import List and Union from typing in importance.py for the log_weights annotation on the mixin.
- Make WeighedPredictiveResults a frozen dataclass with equality disabled that inherits LogWeightsMixin. A NamedTuple cannot take the mixin as a base.
- Make the private _predictiveResults a frozen dataclass with equality disabled, as in the reference.
- In predictive.py, replace the NamedTuple import with dataclass; import LogWeightsMixin from pyro.infer.importance.

## Module architecture
- pyro/infer/importance.py: LogWeightsMixin, then Importance inheriting it. vectorized_importance_weights is unchanged.
- pyro/infer/predictive.py: imports LogWeightsMixin from pyro.infer.importance; defines the two dataclass result types.
- pyro/infer/importance.py must not import pyro/infer/predictive.py.
- tests/infer/test_predictive.py: see Test requirements.

## Workflows
- get_ESS checks emptiness before any tensor operation, so empty input never reaches logsumexp.

## Compatibility
- WeighedPredictiveResults and _predictiveResults stop being tuples: tuple indexing and unpacking no longer work; attribute access is kept.

## Test requirements
- In test_posterior_predictive_svi_manual_guide, add num_samples = 10000 after the num_trials assignment, and pass num_samples to the predictive call.
- In the WeighedPredictive branch, after the log_weights std assertion, assert get_ESS() > 0.8 * num_samples.
- Leave all existing assertions unchanged.
