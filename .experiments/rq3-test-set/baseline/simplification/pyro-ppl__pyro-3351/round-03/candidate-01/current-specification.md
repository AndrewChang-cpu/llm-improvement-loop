## Goals
- Give WeighedPredictiveResults the same self-normalized importance-sampling analytics Importance provides: normalized weights, log normalizer, and effective sample size (ESS).
- Implement these analytics once, in a mixin shared by both classes.

## Scope
- In scope: the shared mixin, its use by both classes, converting WeighedPredictiveResults and _predictiveResults to frozen dataclasses, and the test extension.
- Out of scope: WeighedPredictive sampling and log-weight computation, the bodies of WeighedPredictive.call and forward, and new ops helpers.

## Workflows
- A caller obtains a WeighedPredictiveResults from WeighedPredictive and calls get_ESS with no arguments; for non-empty weights it returns a scalar tensor.
- ESS for normalized weights w_i (summing to 1) is 1 / sum_i(w_i^2). Compute it in log space: take the log-sum-exp of twice the log-normalized weights, negate it, and exponentiate.
- get_normalized_weights(log_scale=False) subtracts the log-sum-exp of the log weights from each log weight. Return that result when log_scale is true; otherwise return its exponential.
- get_log_normalizer returns the log of the mean of the unnormalized weights: the log-sum-exp of the log weights minus the log of their element count.
- Empty input (log_weights has length zero) is not an exception. Warn and return:
  - get_ESS warns "The log_weights list is empty, effective sample size is zero." and returns the number 0.
  - get_normalized_weights warns "The log_weights list is empty. There is nothing to normalize." and returns nothing.
  - get_log_normalizer warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns nothing.

## Data model
- WeighedPredictiveResults is a frozen dataclass with identity-based equality (generated value equality disabled). Fields in order: samples (dict or tuple), log_weights (tensor), guide_log_prob (tensor), model_log_prob (tensor). WeighedPredictive.call and forward construct it with keyword arguments.
- _predictiveResults, the private container from internal prediction helpers, is a frozen dataclass with identity-based equality. Fields in order: samples (dict) and trace (a trace or a list of traces). Callers read fields by name.
- Importance.log_weights is a list of floats or tensors; WeighedPredictiveResults.log_weights is a tensor. The mixin accepts both, converting a list to a tensor before computing.
- The mixin depends only on log_weights. It must not read num_samples or any other attribute WeighedPredictiveResults lacks.

## API contracts
- LogWeightsMixin provides get_log_normalizer (no arguments), get_normalized_weights (one optional boolean log_scale, default false), and get_ESS (no arguments). Its declared log_weights type is a list of floats or tensors, or a tensor.
- Importance inherits from the trace-posterior base and LogWeightsMixin. WeighedPredictiveResults inherits from LogWeightsMixin.
- get_ESS returns a tensor, or the number 0 when input is empty. get_normalized_weights and get_log_normalizer return a tensor, or nothing when input is empty.

## Module architecture
- Place LogWeightsMixin in pyro/infer/importance.py next to Importance. Move the three analytics methods from Importance into it. Importance keeps its constructor and trace generation.
- Place WeighedPredictiveResults and _predictiveResults in pyro/infer/predictive.py.

## Dependencies
- predictive.py imports LogWeightsMixin from pyro.infer.importance. importance.py must not import predictive.py.
- Use only modules already imported in these files, plus typing and dataclasses. Add no third-party dependency.
- Remove the NamedTuple import from predictive.py once nothing there uses it.

## Naming
- Keep the names get_ESS, get_normalized_weights, get_log_normalizer, and LogWeightsMixin. Add no new module-level function.

## Validation
- Test emptiness by checking whether the length of log_weights is greater than zero, not its truthiness, since truthiness of a multi-element tensor raises an error.

## Error handling
- Empty input emits a warning through the standard warnings mechanism; get_ESS returns 0 there, never infinity or NaN.

## Documentation
- Each mixin method has a short docstring in the style of the existing Importance methods.

## Maintainability
- Changed modules must pass black --check with the repository configuration.
- Keep exactly two blank lines between the end of the Importance class and vectorized_importance_weights, and re-check after removing the methods.
- Remove any import the change leaves unused.

## Compatibility
- Importance.get_ESS and get_normalized_weights return the same values as before for non-empty lists.
- Importance.get_log_normalizer divides by the element count of log_weights, not num_samples; results match when the two are equal.
- WeighedPredictiveResults and _predictiveResults stop behaving as tuples. Code that indexes or unpacks them breaks; code reading named fields keeps working.

## Behavioral acceptance criteria
- For a WeighedPredictive result with a guide matching the model, weights are near uniform and get_ESS exceeds 0.8 times the guide sample count.
- WeighedPredictiveResults with empty log_weights: get_ESS emits the empty-input warning and returns 0, never infinity.

## Test requirements
- In tests/infer/test_predictive.py, extend the existing posterior predictive test with a manual guide. Bind the sample count to a named variable, use it in the predictive call, and assert get_ESS with no arguments exceeds 0.8 times that variable.
- Place this assertion in the WeighedPredictive branch, directly after the existing log-weight spread check below 0.6. That branch has no loop, so do not put the assertion in one.
- The test must exercise the WeighedPredictiveResults path, not only Importance.
