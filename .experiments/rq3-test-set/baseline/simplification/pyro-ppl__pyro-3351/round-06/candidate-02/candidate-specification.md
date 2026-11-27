## Goals
- Give WeighedPredictiveResults the normalized weights, log normalizer, and effective sample size (ESS) that Importance has, via one shared mixin.

## Scope
- In scope: the mixin, both classes, frozen dataclasses, and the test. Out of scope: WeighedPredictive sampling and log-weight computation.

## Workflows
- ESS is 1 over the sum of squared normalized weights, computed in log space: log-sum-exp of twice the log-normalized weights, negated, then exponentiated.
- Normalized weights subtract the log-sum-exp of the log weights from each log weight. Return that in log scale when requested, otherwise its exponential.
- The log normalizer is the log-sum-exp of the log weights minus the log of their element count.
- Empty input warns and returns without raising:
  - get_ESS warns "The log_weights list is empty, effective sample size is zero." and returns 0, never infinity or NaN.
  - get_normalized_weights warns "The log_weights list is empty. There is nothing to normalize." and returns nothing.
  - get_log_normalizer warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns nothing.
- Test emptiness with the length of log_weights, since truthiness raises for multi-element tensors.

## Data model
- WeighedPredictiveResults: frozen, identity-based equality. Fields in order: samples (dict or tuple), log_weights, guide_log_prob, model_log_prob (tensors). WeighedPredictive passes keyword arguments.
- _predictiveResults: frozen, identity-based equality. Fields in order: samples (dict), trace (trace or list of traces).
- Importance.log_weights may be floats or tensors. Convert lists to tensors first.

## API contracts
- LogWeightsMixin provides get_log_normalizer, get_normalized_weights (optional boolean log_scale, default false), and get_ESS.
- Importance and WeighedPredictiveResults both inherit from LogWeightsMixin; Importance also keeps its trace-posterior base.
- get_ESS returns a tensor, or 0 when empty. The other two return a tensor, or nothing when empty.

## Module architecture
- Place LogWeightsMixin in pyro/infer/importance.py beside Importance, moving the three methods into it. Importance keeps its constructor.
- Place both result definitions in pyro/infer/predictive.py, which imports LogWeightsMixin from importance.py. importance.py must not import predictive.py.
- Add no third-party dependency. Remove the NamedTuple import.

## Maintainability
- Give each mixin method a short Importance-style docstring. Changed modules must pass black --check. Remove unused imports.

## Compatibility
- Importance keeps its values for non-empty lists. Its get_log_normalizer divides by the element count of log_weights, not num_samples.
- Both result classes stop behaving as tuples: indexing and unpacking break.

## Behavioral acceptance criteria
- For a WeighedPredictive result whose guide matches the model, weights are near uniform and get_ESS exceeds 0.8 times the guide sample count.

## Test requirements
- In tests/infer/test_predictive.py, extend the existing posterior predictive test with a manual guide. Bind the sample count to a named variable, pass it to the predictive call, and assert get_ESS exceeds 0.8 times that variable.
- Place this assertion in the WeighedPredictive branch, after the log-weight spread check. Use no loop; exercise WeighedPredictiveResults, not only Importance.
