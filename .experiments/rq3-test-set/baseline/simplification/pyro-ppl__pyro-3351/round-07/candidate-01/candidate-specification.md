## Goals
- Give WeighedPredictiveResults Importance's normalized weights, log normalizer, and effective sample size (ESS) via one mixin.
- Out of scope: sampling, log-weight computation, call and forward bodies.

## Workflows
- ESS is 1 divided by the sum of squared normalized weights; in log space, exponentiate the negated log-sum-exp of twice the log-normalized weights.
- Normalized weights subtract the log-sum-exp of the log weights from each log weight. Return it in log scale when requested, otherwise its exponential.
- The log normalizer is the log-sum-exp of the log weights minus the log of their element count.
- Empty input warns without raising:
  - get_ESS warns "The log_weights list is empty, effective sample size is zero." and returns 0, never infinity or NaN.
  - get_normalized_weights warns "The log_weights list is empty. There is nothing to normalize." and returns nothing.
  - get_log_normalizer warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns nothing.
- Test emptiness by element count, not truthiness, which raises for multi-element tensors.

## Data model
- WeighedPredictiveResults: frozen, identity-based equality. Fields in order: samples (dict or tuple), log_weights, guide_log_prob, model_log_prob (tensors). WeighedPredictive passes keyword arguments.
- _predictiveResults: frozen, identity-based equality. Fields in order: samples (dict), trace (trace or list of traces).
- Convert list log_weights to tensors first.

## API contracts
- LogWeightsMixin provides get_log_normalizer, get_normalized_weights (optional boolean log_scale, default false), and get_ESS. Importance and WeighedPredictiveResults inherit it.
- Non-empty calls return tensors; empty input gives 0 from get_ESS and nothing from the others.

## Module architecture
- Move the three methods into LogWeightsMixin in pyro/infer/importance.py; Importance keeps its constructor and trace generation.
- Place both result definitions in pyro/infer/predictive.py.

## Dependencies
- predictive.py imports LogWeightsMixin from pyro.infer.importance; importance.py must not import predictive.py.
- Add no third-party dependency; remove the NamedTuple import.

## Maintainability
- Mixin methods get short docstrings. Changed modules pass black --check, with exactly two blank lines before vectorized_importance_weights.

## Compatibility
- Importance keeps its non-empty results; its get_log_normalizer divides by element count, not num_samples.
- Result classes lose tuple indexing and unpacking.

## Behavioral acceptance criteria
- With a guide matching the model, weights are near uniform and get_ESS exceeds 0.8 times the guide sample count.

## Test requirements
- Extend the posterior predictive test in tests/infer/test_predictive.py with a manual guide. Bind the sample count to a variable, pass it to the predictive call, and assert get_ESS exceeds 0.8 times it.
- Put the assertion in the WeighedPredictive branch after the log-weight spread check, with no loop.
