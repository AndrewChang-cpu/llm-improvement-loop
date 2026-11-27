## Goals
- Share normalized weights, log normalizer, and effective sample size (ESS) through one mixin.
- Out of scope: WeighedPredictive sampling, call and forward bodies, log-weight computation.

## Workflows
- WeighedPredictive results return a scalar tensor from get_ESS when weights are non-empty.
- ESS equals 1 divided by the sum of squared normalized weights; in log space, exponentiate the negated log-sum-exp of twice the log-normalized weights.
- Normalized log weights subtract the log-sum-exp of the log weights from each log weight; with log scale requested return them, otherwise exponentiate.
- The log normalizer is the log-sum-exp of the log weights minus the log of their element count, not num_samples.
- Empty input warns and returns without raising:
  - get_ESS warns "The log_weights list is empty, effective sample size is zero." and returns 0.
  - get_normalized_weights warns "The log_weights list is empty. There is nothing to normalize." and returns nothing.
  - get_log_normalizer warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns nothing.
- Test emptiness by element count, not truthiness, which raises for multi-element tensors.

## Data model
- WeighedPredictiveResults: frozen dataclass, identity-based equality. Fields in order: samples (dict or tuple), log_weights, guide_log_prob, model_log_prob (tensors). Constructed by keyword arguments.
- _predictiveResults: frozen dataclass, identity-based equality. Fields in order: samples (dict), trace (trace or list of traces).
- Convert list-valued Importance.log_weights (floats or tensors) to tensors first.

## API contracts
- LogWeightsMixin provides get_log_normalizer, get_normalized_weights (optional boolean log_scale, default false), and get_ESS.
- Importance and WeighedPredictiveResults inherit from LogWeightsMixin.
- get_ESS returns a tensor, or 0 when empty; the others return a tensor, or nothing when empty.

## Module architecture
- Move the three analytics methods into LogWeightsMixin in pyro/infer/importance.py; Importance keeps its constructor and trace generation.
- Place both result definitions in pyro/infer/predictive.py.

## Dependencies
- predictive.py imports LogWeightsMixin from pyro.infer.importance. importance.py must not import predictive.py.
- Add no third-party dependency. Remove the NamedTuple import.

## Maintainability
- Mixin methods get short docstrings. Changed modules pass black --check, with exactly two blank lines before vectorized_importance_weights. Remove unused imports.

## Compatibility
- Importance keeps its values for non-empty lists.
- Both result classes stop behaving as tuples: indexing and unpacking break.

## Behavioral acceptance criteria
- For a WeighedPredictive result with a matching guide, weights are near uniform and get_ESS exceeds 0.8 times the guide sample count.

## Test requirements
- Extend the existing posterior predictive test in tests/infer/test_predictive.py with a manual guide. Bind the sample count to a variable passed to the predictive call; assert get_ESS exceeds 0.8 times it.
- Place the assertion in the WeighedPredictive branch after the log-weight spread check, without a loop, to exercise WeighedPredictiveResults.
