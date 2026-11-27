## Goals
- Give WeighedPredictiveResults Importance's normalized weights, log normalizer, and effective sample size (ESS), via one shared mixin.
- Out of scope: WeighedPredictive sampling, log-weight computation, call and forward bodies.

## Workflows
- A WeighedPredictiveResults from WeighedPredictive returns a scalar tensor from get_ESS when weights are non-empty.
- ESS equals 1 divided by the sum of squared normalized weights. In log space, negate the log-sum-exp of twice the log-normalized weights, then exponentiate.
- Normalized weights subtract the log-sum-exp of the log weights from each log weight. With log scale requested, return that; otherwise its exponential.
- The log normalizer is the log-sum-exp of the log weights minus the log of their element count.
- Empty input warns and returns without raising:
  - get_ESS warns "The log_weights list is empty, effective sample size is zero." and returns 0, never infinity or NaN.
  - get_normalized_weights warns "The log_weights list is empty. There is nothing to normalize." and returns nothing.
  - get_log_normalizer warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns nothing.
- Test emptiness by element count, not truthiness, which raises for multi-element tensors.

## Data model
- WeighedPredictiveResults: frozen, identity-based equality. Fields in order: samples (dict or tuple), log_weights, guide_log_prob, model_log_prob (tensors). WeighedPredictive passes keyword arguments.
- _predictiveResults: frozen, identity-based equality. Fields in order: samples (dict), trace (trace or list of traces).
- Importance.log_weights may be a list of floats or tensors; convert lists to tensors first.

## API contracts
- LogWeightsMixin provides get_log_normalizer, get_normalized_weights (optional boolean log_scale, default false), and get_ESS.
- Importance and WeighedPredictiveResults inherit from LogWeightsMixin.
- get_ESS returns a tensor, or 0 when empty. The other two return a tensor, or nothing when empty.

## Module architecture
- Move the three analytics methods into LogWeightsMixin in pyro/infer/importance.py, beside Importance, which keeps its constructor and trace generation.
- Place both result definitions in pyro/infer/predictive.py.

## Dependencies
- predictive.py imports LogWeightsMixin from pyro.infer.importance. importance.py must not import predictive.py.
- Add no third-party dependency. Remove the NamedTuple import.

## Maintainability
- Mixin methods get short Importance-style docstrings. Changed modules pass black --check, with exactly two blank lines before vectorized_importance_weights. Remove unused imports.

## Compatibility
- Importance keeps its values for non-empty lists. Its get_log_normalizer divides by the element count, not num_samples.
- Both result classes stop behaving as tuples: indexing and unpacking break.

## Behavioral acceptance criteria
- For a WeighedPredictive result whose guide matches the model, weights are near uniform and get_ESS exceeds 0.8 times the guide sample count.

## Test requirements
- Extend the existing posterior predictive test in tests/infer/test_predictive.py with a manual guide. Bind the sample count to a named variable, pass it to the predictive call, and assert get_ESS exceeds 0.8 times it.
- Place this assertion in the WeighedPredictive branch, after the log-weight spread check, without a loop, so it exercises WeighedPredictiveResults.
