## Goals
- Give WeighedPredictiveResults the self-normalized importance-sampling analytics of Importance (normalized weights, log normalizer, effective sample size or ESS), implemented once in a shared mixin.

## Scope
- In scope: the mixin, its use by both classes, frozen dataclasses, and the test extension.
- Out of scope: WeighedPredictive sampling, log-weight computation, and the bodies of WeighedPredictive.call and forward.

## Workflows
- get_ESS with no arguments on a WeighedPredictiveResults returns a scalar tensor for non-empty weights.
- For normalized weights w_i, ESS equals 1 / sum_i(w_i^2). Compute it in log space: negate the log-sum-exp of twice the log-normalized weights, then exponentiate.
- get_normalized_weights(log_scale=False) subtracts the log-sum-exp of the log weights from each log weight, returning that when log_scale is true; otherwise its exponential.
- get_log_normalizer returns the log-sum-exp of the log weights minus the log of their element count.
- Empty log_weights (length zero) is not an exception. Warn and return:
  - get_ESS warns "The log_weights list is empty, effective sample size is zero." and returns 0, never infinity or NaN.
  - get_normalized_weights warns "The log_weights list is empty. There is nothing to normalize." and returns nothing.
  - get_log_normalizer warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns nothing.

## Data model
- WeighedPredictiveResults is a frozen dataclass with identity-based equality. Fields in order: samples (dict or tuple), log_weights, guide_log_prob, and model_log_prob (tensors). WeighedPredictive uses keyword construction.
- _predictiveResults is a frozen dataclass with identity-based equality. Fields in order: samples (dict) and trace (a trace or a list of traces).
- The mixin accepts log_weights as a list of floats or tensors, or as a tensor; lists are converted first. It reads only log_weights, never num_samples.

## API contracts
- LogWeightsMixin provides get_log_normalizer (no arguments), get_normalized_weights (optional boolean log_scale, default false), and get_ESS (no arguments).
- Importance keeps its trace-posterior base and also inherits LogWeightsMixin. WeighedPredictiveResults inherits LogWeightsMixin.
- get_ESS returns a tensor, or the number 0 for empty input. get_normalized_weights and get_log_normalizer return a tensor, or nothing for empty input.

## Module architecture
- Put LogWeightsMixin in pyro/infer/importance.py beside Importance, moving the three analytics methods there. Importance keeps its constructor and trace generation.
- Put WeighedPredictiveResults and _predictiveResults in pyro/infer/predictive.py.

## Dependencies
- predictive.py imports LogWeightsMixin from pyro.infer.importance. importance.py must not import predictive.py.
- Use only already-imported modules plus typing and dataclasses; add no third-party dependency. Remove the NamedTuple import from predictive.py once unused.

## Validation
- Check emptiness with length greater than zero, not truthiness, because truthiness of a multi-element tensor raises an error.

## Documentation
- Each mixin method has a short docstring in the style of the existing Importance methods.

## Maintainability
- Changed modules pass black --check with the repository configuration. Keep exactly two blank lines between the Importance class and vectorized_importance_weights. Remove imports left unused.

## Compatibility
- Importance.get_ESS and get_normalized_weights return unchanged values for non-empty lists.
- Importance.get_log_normalizer divides by the element count of log_weights, not num_samples.
- Both result dataclasses stop behaving as tuples: named fields work; indexing and unpacking break.

## Behavioral acceptance criteria
- For a WeighedPredictive result with a guide matching the model, weights are near uniform and get_ESS exceeds 0.8 times the guide sample count.
- Empty log_weights in WeighedPredictiveResults: get_ESS warns and returns 0.

## Test requirements
- In tests/infer/test_predictive.py, extend the existing posterior predictive test with a manual guide: bind the sample count to a named variable, pass it to the predictive call, and assert get_ESS with no arguments exceeds 0.8 times that variable.
- Place this assertion in the WeighedPredictive branch, directly after the existing log-weight spread check below 0.6, outside any loop. It must exercise WeighedPredictiveResults, not only Importance.
