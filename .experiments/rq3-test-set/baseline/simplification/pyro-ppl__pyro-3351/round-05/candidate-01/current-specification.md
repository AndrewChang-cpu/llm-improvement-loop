## Goals
- Give WeighedPredictiveResults the self-normalized importance-sampling analytics that Importance has: normalized weights, log normalizer, and effective sample size (ESS).
- Implement them once, in a mixin shared by both classes.

## Scope
- In scope: the shared mixin, its use by both classes, frozen dataclasses, and the test extension.
- Out of scope: WeighedPredictive sampling, log-weight computation, WeighedPredictive.call and forward bodies, and new ops helpers.

## Workflows
- A WeighedPredictiveResults from WeighedPredictive returns a scalar tensor from get_ESS with no arguments when weights are non-empty.
- For normalized weights w_i summing to 1, ESS is 1 / sum_i(w_i^2). Compute it in log space: take the log-sum-exp of twice the log-normalized weights, negate, and exponentiate.
- get_normalized_weights(log_scale=False) subtracts the log-sum-exp of the log weights from each log weight. Return that when log_scale is true; otherwise its exponential.
- get_log_normalizer returns the log-sum-exp of the log weights minus the log of their element count.
- Empty input (length zero) is not an exception. Warn and return:
  - get_ESS warns "The log_weights list is empty, effective sample size is zero." and returns 0, never infinity or NaN.
  - get_normalized_weights warns "The log_weights list is empty. There is nothing to normalize." and returns nothing.
  - get_log_normalizer warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns nothing.

## Data model
- WeighedPredictiveResults: frozen dataclass, identity-based equality. Fields in order: samples (dict or tuple), log_weights, guide_log_prob, model_log_prob (tensors). WeighedPredictive uses keyword arguments.
- _predictiveResults: frozen dataclass, identity-based equality. Fields in order: samples (dict), trace (trace or list of traces).
- Importance.log_weights may be a list of floats or tensors; the mixin accepts lists and tensors, converting lists first. It reads only log_weights, never num_samples.

## API contracts
- LogWeightsMixin provides get_log_normalizer (no arguments), get_normalized_weights (optional boolean log_scale, default false), and get_ESS (no arguments).
- Importance inherits from the trace-posterior base and LogWeightsMixin. WeighedPredictiveResults inherits from LogWeightsMixin.
- get_ESS returns a tensor, or the number 0 when empty. The other two return a tensor, or nothing when empty.

## Module architecture
- Place LogWeightsMixin in pyro/infer/importance.py next to Importance, moving the three analytics methods into it. Importance keeps its constructor and trace generation.
- Place WeighedPredictiveResults and _predictiveResults in pyro/infer/predictive.py.

## Dependencies
- predictive.py imports LogWeightsMixin from pyro.infer.importance. importance.py must not import predictive.py.
- Use only already-imported modules, plus typing and dataclasses. Add no third-party dependency. Remove the NamedTuple import from predictive.py once unused.

## Validation
- Test emptiness by checking the length of log_weights is greater than zero, not its truthiness, which raises for multi-element tensors.

## Documentation
- Each mixin method has a short docstring matching the existing Importance style.

## Maintainability
- Changed modules must pass black --check. Keep exactly two blank lines between Importance and vectorized_importance_weights, and re-check after removing methods. Remove imports left unused.

## Compatibility
- Importance.get_ESS and get_normalized_weights keep their values for non-empty lists. Importance.get_log_normalizer divides by the element count of log_weights, not num_samples.
- Both result classes stop behaving as tuples: named field access works; indexing and unpacking break.

## Behavioral acceptance criteria
- For a WeighedPredictive result whose guide matches the model, weights are near uniform and get_ESS exceeds 0.8 times the guide sample count.
- Empty log_weights in WeighedPredictiveResults: get_ESS warns and returns 0.

## Test requirements
- In tests/infer/test_predictive.py, extend the existing posterior predictive test with a manual guide. Bind the sample count to a named variable, pass it to the predictive call, and assert get_ESS exceeds 0.8 times that variable.
- Place this assertion in the WeighedPredictive branch, directly after the log-weight spread check below 0.6. Do not use a loop.
- The test must exercise WeighedPredictiveResults, not only Importance.
