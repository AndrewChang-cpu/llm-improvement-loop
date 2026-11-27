## Goals
- Give WeighedPredictiveResults the same self-normalized importance-sampling analytics as Importance: normalized weights, log normalizer, and effective sample size (ESS).
- Implement them once, in a mixin shared by both classes.

## Scope
- In scope: the shared mixin, its use by both classes, frozen dataclasses for both result classes, and the test extension.
- Out of scope: WeighedPredictive sampling, log-weight computation, WeighedPredictive.call and forward bodies, and new ops helpers.

## Workflows
- Calling get_ESS with no arguments on a WeighedPredictiveResults from WeighedPredictive returns a scalar tensor for non-empty weights.
- ESS for normalized weights w_i (summing to 1) is 1 / sum_i(w_i^2). Compute it in log space: log-sum-exp of twice the log-normalized weights, negated, then exponentiated.
- get_normalized_weights(log_scale=False) subtracts the log-sum-exp of the log weights from each log weight. Return that result when log_scale is true, otherwise its exponential.
- get_log_normalizer returns the log of the mean of the unnormalized weights: log-sum-exp of the log weights minus the log of their element count.
- Empty input (log_weights has length zero) is not an exception. Warn through the standard warnings mechanism and return:
  - get_ESS warns "The log_weights list is empty, effective sample size is zero." and returns the number 0, never infinity or NaN.
  - get_normalized_weights warns "The log_weights list is empty. There is nothing to normalize." and returns nothing.
  - get_log_normalizer warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns nothing.

## Data model
- WeighedPredictiveResults is a frozen dataclass with identity-based equality (no generated value equality). Fields in order: samples (dict or tuple), log_weights, guide_log_prob, model_log_prob (all tensors). WeighedPredictive.call and forward construct it with keyword arguments.
- _predictiveResults, the private container from internal prediction helpers, is a frozen dataclass with identity-based equality. Fields in order: samples (dict) and trace (a trace or list of traces). Callers read fields by name.
- Importance.log_weights is a list of floats or tensors; WeighedPredictiveResults.log_weights is a tensor. The mixin accepts both, converting lists to tensors.
- The mixin depends only on log_weights, not num_samples or other attributes WeighedPredictiveResults lacks.

## API contracts
- LogWeightsMixin provides get_log_normalizer (no arguments), get_normalized_weights (optional boolean log_scale, default false), and get_ESS (no arguments). Its log_weights type is a list of floats or tensors, or a tensor.
- Importance inherits from the trace-posterior base and LogWeightsMixin. WeighedPredictiveResults inherits from LogWeightsMixin.
- Non-empty input returns tensors. Empty input returns the number 0 from get_ESS and nothing from the other two methods.

## Module architecture
- Place LogWeightsMixin in pyro/infer/importance.py next to Importance. Move the three analytics methods into it. Importance keeps its constructor and trace generation.
- Place WeighedPredictiveResults and _predictiveResults in pyro/infer/predictive.py.

## Dependencies
- predictive.py imports LogWeightsMixin from pyro.infer.importance. importance.py must not import predictive.py.
- Use only modules already imported in these files, plus typing and dataclasses; add no third-party dependency. Remove the NamedTuple import from predictive.py once unused.

## Naming
- Keep get_ESS, get_normalized_weights, get_log_normalizer, and LogWeightsMixin. Add no new module-level function.

## Validation
- Test emptiness with len(log_weights) > 0, not truthiness, which raises on multi-element tensors.

## Documentation
- Mixin methods have short docstrings matching Importance's style.

## Maintainability
- Changed modules must pass black --check with the repository configuration.
- Keep two blank lines before vectorized_importance_weights, rechecked after removing the methods.
- Remove any import the change leaves unused.

## Compatibility
- Importance.get_ESS and get_normalized_weights return unchanged values for non-empty lists.
- Importance.get_log_normalizer divides by the element count of log_weights, not num_samples.
- WeighedPredictiveResults and _predictiveResults stop behaving as tuples. Indexing or unpacking them breaks; named-field access keeps working.

## Behavioral acceptance criteria
- For a WeighedPredictive result with a guide matching the model, weights are near uniform and get_ESS exceeds 0.8 times the guide sample count.
- Empty WeighedPredictiveResults: get_ESS warns, returns 0, and never returns infinity.

## Test requirements
- In tests/infer/test_predictive.py, extend the existing posterior predictive test with a manual guide: bind the sample count to a named variable, use it in the predictive call, and assert get_ESS exceeds 0.8 times it.
- Place this assertion in the WeighedPredictive branch, directly after the existing log-weight spread check below 0.6. That branch has no loop.
- The test must exercise the WeighedPredictiveResults path, not only Importance.
