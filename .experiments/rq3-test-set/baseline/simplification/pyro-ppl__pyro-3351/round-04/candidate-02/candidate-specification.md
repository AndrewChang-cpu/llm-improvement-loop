## Goals
- Give WeighedPredictiveResults the normalized weights, log normalizer, and effective sample size (ESS) that Importance has, implemented once in a shared mixin.

## Scope
- In scope: the mixin, its use by both classes, frozen dataclasses for WeighedPredictiveResults and _predictiveResults, and the test extension.
- Out of scope: WeighedPredictive sampling, log-weight computation, WeighedPredictive.call and forward bodies, and new ops helpers.

## Workflows
- A WeighedPredictiveResults caller calling get_ESS with no arguments gets a scalar tensor for non-empty weights.
- For normalized weights w_i (summing to 1), ESS is 1 / sum_i(w_i^2). Compute it in log space: negate the log-sum-exp of twice the log-normalized weights, then exponentiate.
- get_normalized_weights(log_scale=False) subtracts the log-sum-exp of the log weights from each log weight; return that if log_scale is true, otherwise its exponential.
- get_log_normalizer returns the log-sum-exp of the log weights minus the log of their element count.
- Empty input (log_weights has length zero) warns and returns instead of raising:
  - get_ESS warns "The log_weights list is empty, effective sample size is zero." and returns 0, never infinity or NaN.
  - get_normalized_weights warns "The log_weights list is empty. There is nothing to normalize." and returns nothing.
  - get_log_normalizer warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns nothing.

## Data model
- WeighedPredictiveResults is a frozen, identity-compared dataclass. Fields in order: samples (dict or tuple), log_weights, guide_log_prob, and model_log_prob (tensors). WeighedPredictive passes them as keyword arguments.
- _predictiveResults is a frozen, identity-compared dataclass. Fields in order: samples (dict) and trace (a trace or a list of traces).
- Importance.log_weights may be a list of floats or tensors; WeighedPredictiveResults.log_weights is a tensor. The mixin accepts either, converting a list to a tensor first.
- The mixin reads only log_weights, never num_samples.

## API contracts
- LogWeightsMixin provides get_log_normalizer(), get_normalized_weights(log_scale=False), and get_ESS(). Its log_weights is a list of floats or tensors, or a tensor.
- Importance inherits from the trace-posterior base and LogWeightsMixin. WeighedPredictiveResults inherits from LogWeightsMixin.
- get_ESS returns a tensor, or 0 for empty input. get_normalized_weights and get_log_normalizer return a tensor, or nothing for empty input.

## Module architecture
- Put LogWeightsMixin in pyro/infer/importance.py beside Importance, moving the three analytics methods there. Importance keeps its constructor and trace generation.
- Put WeighedPredictiveResults and _predictiveResults in pyro/infer/predictive.py.

## Dependencies
- predictive.py imports LogWeightsMixin from pyro.infer.importance. importance.py must not import predictive.py.
- Use only modules already imported in these files, plus typing and dataclasses. Add no third-party dependency. Remove the NamedTuple import from predictive.py.

## Validation
- Test emptiness with len(log_weights) > 0, not truthiness, which fails for multi-element tensors.

## Documentation
- Each mixin method has a short docstring in the style of the existing Importance methods.

## Maintainability
- Changed modules must pass black --check with the repository configuration.
- Keep exactly two blank lines between the Importance class and vectorized_importance_weights.
- Remove imports the change leaves unused.

## Compatibility
- Importance.get_ESS and get_normalized_weights are unchanged for non-empty lists. get_log_normalizer divides by the element count of log_weights, not num_samples.
- Both dataclasses stop behaving as tuples: named fields keep working; indexing and unpacking break.

## Behavioral acceptance criteria
- A guide matching the model gives near-uniform weights; get_ESS exceeds 0.8 times the guide sample count.
- Empty log_weights in WeighedPredictiveResults: get_ESS warns and returns 0.

## Test requirements
- In tests/infer/test_predictive.py, extend the existing posterior predictive test with a manual guide. Bind the sample count to a named variable, pass it to the predictive call, and assert get_ESS() exceeds 0.8 times it.
- Place this assertion in the WeighedPredictive branch, directly after the log-weight spread check below 0.6, not in a loop.
- The test must exercise WeighedPredictiveResults, not only Importance.
