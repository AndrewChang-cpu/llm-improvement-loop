## Goals
- Give WeighedPredictiveResults Importance's normalized weights, log normalizer, and effective sample size (ESS) through one shared mixin.
- Out of scope: WeighedPredictive sampling, log-weight computation, call and forward bodies.

## Workflows
- WeighedPredictive results return a scalar tensor from get_ESS when weights are non-empty.
- ESS is 1 divided by the sum of squared normalized weights. In log space, negate the log-sum-exp of twice the log-normalized weights, then exponentiate.
- Normalized weights are log weights minus their log-sum-exp. Return that with log scale requested, otherwise its exponential.
- The log normalizer is the log-sum-exp of the log weights minus the log of their element count.
- Empty input warns and returns without raising:
  - get_ESS warns "The log_weights list is empty, effective sample size is zero." and returns 0, never infinity or NaN.
  - get_normalized_weights warns "The log_weights list is empty. There is nothing to normalize." and returns nothing.
  - get_log_normalizer warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns nothing.
- Test emptiness by element count, not truthiness.

## Data model
- WeighedPredictiveResults: frozen, identity-based equality. Fields in order: samples (dict or tuple), log_weights, guide_log_prob, model_log_prob (tensors). WeighedPredictive passes keyword arguments.
- _predictiveResults: frozen, identity-based equality. Fields in order: samples (dict), trace (trace or list of traces).
- Convert list-valued Importance.log_weights (floats or tensors) to tensors first.

## API contracts
- LogWeightsMixin provides get_log_normalizer, get_normalized_weights (optional boolean log_scale, default false), and get_ESS. Importance and WeighedPredictiveResults inherit it.

## Module architecture
- Move the three analytics methods into LogWeightsMixin in pyro/infer/importance.py, keeping Importance's constructor and trace generation.
- Place both result definitions in pyro/infer/predictive.py.

## Dependencies
- predictive.py imports LogWeightsMixin from pyro.infer.importance; importance.py must not import predictive.py.
- Add no third-party dependency; remove the NamedTuple import.

## Maintainability
- Mixin methods get short Importance-style docstrings. Changed modules pass black --check, with exactly two blank lines before vectorized_importance_weights. Remove unused imports.

## Compatibility
- Importance keeps its values for non-empty lists; its get_log_normalizer divides by element count, not num_samples.
- Both result classes stop behaving as tuples.

## Behavioral acceptance criteria
- When the guide matches the model, weights are near uniform and get_ESS exceeds 0.8 times the guide sample count.

## Test requirements
- Extend the posterior predictive test in tests/infer/test_predictive.py with a manual guide. Bind the sample count to a variable, pass it to the predictive call, and, in the WeighedPredictive branch after the log-weight spread check, assert get_ESS exceeds 0.8 times it without a loop.
