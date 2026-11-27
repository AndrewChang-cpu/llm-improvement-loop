## Goals
- Give WeighedPredictiveResults the self-normalized importance-sampling analytics Importance has: normalized weights, log normalizer, and effective sample size (ESS).
- Implement these analytics once, in a mixin shared by both classes.

## Scope
- In scope: the shared mixin, its use by both classes, frozen dataclasses for WeighedPredictiveResults and _predictiveResults, and the test extension.
- Out of scope: WeighedPredictive sampling, log-weight computation, the bodies of WeighedPredictive.call and forward, and new ops helpers.

## Workflows
- A caller gets a WeighedPredictiveResults from WeighedPredictive and calls get_ESS with no arguments; for non-empty weights it returns a scalar tensor.
- For normalized weights w_i (summing to 1), ESS is 1 / sum_i(w_i^2). Compute it in log space: take the log-sum-exp of twice the log-normalized weights, negate it, and exponentiate.
- get_normalized_weights(log_scale=False) subtracts the log-sum-exp of the log weights from each log weight. Return that when log_scale is true; otherwise return its exponential.
- get_log_normalizer returns the log-sum-exp of the log weights minus the log of their element count.
- Empty input (log_weights has length zero) is not an exception. Warn and return:
  - get_ESS warns "The log_weights list is empty, effective sample size is zero." and returns 0, never infinity or NaN.
  - get_normalized_weights warns "The log_weights list is empty. There is nothing to normalize." and returns nothing.
  - get_log_normalizer warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns nothing.

## Data model
- WeighedPredictiveResults is a frozen dataclass with identity-based equality. Fields in order: samples (dict or tuple), log_weights, guide_log_prob, and model_log_prob (tensors). WeighedPredictive constructs it with keyword arguments.
- _predictiveResults is a frozen dataclass with identity-based equality. Fields in order: samples (dict) and trace (a trace or a list of traces).
- Importance.log_weights is a list of floats or tensors; WeighedPredictiveResults.log_weights is a tensor. The mixin accepts both, converting a list to a tensor first.
- The mixin reads only log_weights, never num_samples.

## API contracts
- LogWeightsMixin provides get_log_normalizer (no arguments), get_normalized_weights (optional boolean log_scale, default false), and get_ESS (no arguments). Its log_weights is a list of floats or tensors, or a tensor.
- Importance inherits from the trace-posterior base and LogWeightsMixin. WeighedPredictiveResults inherits from LogWeightsMixin.
- get_ESS returns a tensor, or the number 0 for empty input. get_normalized_weights and get_log_normalizer return a tensor, or nothing for empty input.

## Module architecture
- Place LogWeightsMixin in pyro/infer/importance.py next to Importance. Move the three analytics methods into it; Importance keeps its constructor and trace generation.
- Place WeighedPredictiveResults and _predictiveResults in pyro/infer/predictive.py.

## Dependencies
- predictive.py imports LogWeightsMixin from pyro.infer.importance. importance.py must not import predictive.py.
- Use only modules already imported in these files, plus typing and dataclasses. Add no third-party dependency. Remove the NamedTuple import from predictive.py once unused.

## Validation
- Test emptiness by checking that the length of log_weights is greater than zero, not its truthiness; truthiness of a multi-element tensor raises an error.

## Documentation
- Each mixin method has a short docstring in the style of the existing Importance methods.

## Maintainability
- Changed modules must pass black --check with the repository configuration.
- Keep exactly two blank lines between the Importance class and vectorized_importance_weights, and re-check after removing the methods.
- Remove any import the change leaves unused.

## Compatibility
- Importance.get_ESS and get_normalized_weights return unchanged values for non-empty lists.
- Importance.get_log_normalizer divides by the element count of log_weights, not num_samples.
- WeighedPredictiveResults and _predictiveResults stop behaving as tuples. Named field access keeps working; indexing and unpacking break.

## Behavioral acceptance criteria
- For a WeighedPredictive result with a guide matching the model, weights are near uniform and get_ESS exceeds 0.8 times the guide sample count.
- Empty log_weights in WeighedPredictiveResults: get_ESS warns and returns 0.

## Test requirements
- In tests/infer/test_predictive.py, extend the existing posterior predictive test with a manual guide. Bind the sample count to a named variable, use it in the predictive call, and assert get_ESS with no arguments exceeds 0.8 times that variable.
- Place this assertion in the WeighedPredictive branch, directly after the existing log-weight spread check below 0.6. Do not put it in a loop; that branch has none.
- The test must exercise WeighedPredictiveResults, not only Importance.
