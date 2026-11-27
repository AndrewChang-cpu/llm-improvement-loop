## Goals
- Give WeighedPredictiveResults the normalized weights, log normalizer, and effective sample size (ESS) that Importance has, implemented once in a shared mixin.

## Scope
- In scope: the mixin, its use by both classes, frozen dataclasses, and the test.
- Out of scope: WeighedPredictive sampling, log-weight computation, and call and forward bodies.

## Workflows
- A WeighedPredictiveResults from WeighedPredictive returns a scalar tensor from get_ESS when weights are non-empty.
- For normalized weights summing to 1, ESS is 1 / sum of squared weights. Compute it in log space: take the log-sum-exp of twice the log-normalized weights, negate, and exponentiate.
- Normalized weights subtract the log-sum-exp of the log weights from each log weight. With log scale requested, return that; otherwise return its exponential.
- The log normalizer is the log-sum-exp of the log weights minus the log of their element count.
- Empty input warns and returns, without raising:
  - get_ESS warns "The log_weights list is empty, effective sample size is zero." and returns 0, never infinity or NaN.
  - get_normalized_weights warns "The log_weights list is empty. There is nothing to normalize." and returns nothing.
  - get_log_normalizer warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns nothing.
- Test emptiness with the length of log_weights, not its truthiness, which raises for multi-element tensors.

## Data model
- WeighedPredictiveResults: frozen dataclass, identity-based equality. Fields in order: samples (dict or tuple), log_weights, guide_log_prob, model_log_prob (tensors). WeighedPredictive passes keyword arguments.
- _predictiveResults: frozen dataclass, identity-based equality. Fields in order: samples (dict), trace (trace or list of traces).
- Importance.log_weights may be a list of floats or tensors. Convert lists to tensors first; read only log_weights.

## API contracts
- LogWeightsMixin provides get_log_normalizer, get_normalized_weights (optional boolean log_scale, default false), and get_ESS.
- Importance inherits from the trace-posterior base and LogWeightsMixin. WeighedPredictiveResults inherits from LogWeightsMixin.
- get_ESS returns a tensor, or the number 0 when empty. The other two return a tensor, or nothing when empty.

## Module architecture
- Place LogWeightsMixin in pyro/infer/importance.py beside Importance, moving the three analytics methods into it. Importance keeps its constructor and trace generation.
- Place both result definitions in pyro/infer/predictive.py.

## Dependencies
- predictive.py imports LogWeightsMixin from pyro.infer.importance. importance.py must not import predictive.py.
- Add no third-party dependency. Remove the NamedTuple import from predictive.py.

## Maintainability
- Each mixin method has a short docstring matching the existing Importance style. Changed modules must pass black --check, with exactly two blank lines between Importance and vectorized_importance_weights. Remove unused imports.

## Compatibility
- Importance keeps its values for non-empty lists. Its get_log_normalizer divides by the element count of log_weights, not num_samples.
- Both result classes stop behaving as tuples: named fields work; indexing and unpacking break.

## Behavioral acceptance criteria
- For a WeighedPredictive result whose guide matches the model, weights are near uniform and get_ESS exceeds 0.8 times the guide sample count.

## Test requirements
- In tests/infer/test_predictive.py, extend the existing posterior predictive test with a manual guide. Bind the sample count to a named variable, pass it to the predictive call, and assert get_ESS exceeds 0.8 times that variable.
- Place this assertion in the WeighedPredictive branch, after the log-weight spread check. Do not use a loop; exercise WeighedPredictiveResults, not only Importance.
