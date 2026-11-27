## Goals
- Give WeighedPredictiveResults the self-normalized importance-sampling analytics that Importance has: normalized weights, log normalizer, and effective sample size (ESS).

## Scope
- Out of scope: WeighedPredictive sampling, log-weight computation, call and forward bodies, and new ops helpers.

## Workflows
- A WeighedPredictiveResults from WeighedPredictive returns a scalar tensor from get_ESS when weights are non-empty.
- For normalized weights w_i, ESS is 1 / sum_i(w_i^2). Compute it in log space: negate the log-sum-exp of twice the log-normalized weights, then exponentiate.
- get_normalized_weights(log_scale=False) subtracts the log-sum-exp of the log weights from each log weight. Return that when log_scale is true; otherwise return its exponential.
- get_log_normalizer returns the log-sum-exp of the log weights minus the log of their element count.
- Empty input is not an exception. Warn and return:
  - get_ESS warns "The log_weights list is empty, effective sample size is zero." and returns 0, never infinity or NaN.
  - get_normalized_weights warns "The log_weights list is empty. There is nothing to normalize." and returns nothing.
  - get_log_normalizer warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns nothing.
- Test emptiness by checking that the length of log_weights is greater than zero, not its truthiness, which raises for multi-element tensors.

## Data model
- WeighedPredictiveResults: frozen dataclass with identity-based equality. Fields in order: samples (dict or tuple), log_weights, guide_log_prob, model_log_prob (tensors). WeighedPredictive passes keyword arguments.
- _predictiveResults: frozen dataclass with identity-based equality. Fields in order: samples (dict), trace (trace or list of traces).
- Importance.log_weights may be floats or tensors. The mixin converts lists to tensors first and reads only log_weights, never num_samples.

## API contracts
- LogWeightsMixin provides get_log_normalizer (no arguments), get_normalized_weights (optional boolean log_scale, default false), and get_ESS (no arguments).
- Importance inherits from the trace-posterior base and LogWeightsMixin. WeighedPredictiveResults inherits from LogWeightsMixin.
- get_ESS returns a tensor, or 0 when empty. The other two return a tensor, or nothing when empty.

## Module architecture
- Put LogWeightsMixin in pyro/infer/importance.py beside Importance, moving the three analytics methods into it.
- Put both result classes in pyro/infer/predictive.py.

## Dependencies
- predictive.py imports LogWeightsMixin from pyro.infer.importance. importance.py must not import predictive.py.
- Use only already-imported modules, plus typing and dataclasses. Add no third-party dependency. Remove the NamedTuple import from predictive.py once unused.

## Maintainability
- Each mixin method has a short docstring matching the existing Importance style.
- Changed modules must pass black --check, keeping exactly two blank lines between Importance and vectorized_importance_weights. Remove unused imports.

## Compatibility
- Importance.get_ESS and get_normalized_weights keep their values for non-empty lists. Importance.get_log_normalizer divides by the element count of log_weights, not num_samples.
- Both result classes stop behaving as tuples: named access works; indexing and unpacking break.

## Test requirements
- In tests/infer/test_predictive.py, extend the existing posterior predictive test with a manual guide. Bind the sample count to a named variable, pass it to the predictive call, and assert get_ESS exceeds 0.8 times that variable.
- In the WeighedPredictive branch, place this assertion directly after the log-weight spread check (below 0.6). Use no loop.
- The test must exercise WeighedPredictiveResults, not only Importance.
