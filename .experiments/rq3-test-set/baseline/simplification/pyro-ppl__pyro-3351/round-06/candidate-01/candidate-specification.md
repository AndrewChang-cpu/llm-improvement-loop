## Scope
- Add effective sample size (ESS), normalized weights, and log normalizer to WeighedPredictiveResults via one shared mixin, matching Importance.
- In scope: the mixin, both classes, frozen dataclasses, and the test. Out of scope: WeighedPredictive sampling, log-weight computation, and forward bodies.

## Workflows
- For normalized weights summing to 1, ESS is 1 / sum of squared weights. Compute it in log space: log-sum-exp of twice the log-normalized weights, negated, then exponentiated.
- Normalized weights subtract the log-sum-exp of the log weights from each log weight. With log scale requested, return that; otherwise its exponential.
- The log normalizer is the log-sum-exp of the log weights minus the log of their element count.
- Empty input warns and returns:
  - get_ESS warns "The log_weights list is empty, effective sample size is zero." and returns 0.
  - get_normalized_weights warns "The log_weights list is empty. There is nothing to normalize." and returns nothing.
  - get_log_normalizer warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns nothing.
- Test emptiness by the length of log_weights, not its truthiness, which raises for multi-element tensors.

## Data model
- WeighedPredictiveResults: frozen, identity-based equality. Fields in order: samples (dict or tuple), log_weights, guide_log_prob, model_log_prob (tensors). WeighedPredictive passes keyword arguments.
- _predictiveResults: frozen, identity-based equality. Fields in order: samples (dict), trace (trace or list of traces).
- Convert list log_weights to tensors first; they may hold floats or tensors.

## API contracts
- LogWeightsMixin provides get_log_normalizer, get_normalized_weights (optional boolean log_scale, default false), and get_ESS. Importance and WeighedPredictiveResults inherit from it.
- get_ESS returns a scalar tensor, or 0 when empty. The other two return a tensor, or nothing when empty.

## Module architecture
- Place LogWeightsMixin in pyro/infer/importance.py beside Importance, moving the three analytics methods into it. Importance keeps its constructor and trace generation.
- Place both result definitions in pyro/infer/predictive.py, which imports the mixin from importance.py. importance.py must not import predictive.py.

## Maintainability
- Give each mixin method a short docstring in Importance's style. Add no third-party dependency. Remove unused imports, including NamedTuple. Changed modules must pass black --check, with two blank lines before vectorized_importance_weights.

## Compatibility
- Importance keeps its values for non-empty lists. Its get_log_normalizer divides by the element count of log_weights, not num_samples.
- Both result classes stop behaving as tuples.

## Behavioral acceptance criteria
- For a WeighedPredictive result whose guide matches the model, get_ESS exceeds 0.8 times the guide sample count.

## Test requirements
- In tests/infer/test_predictive.py, extend the existing posterior predictive test with a manual guide. Bind the sample count to a named variable, pass it to the predictive call, and assert get_ESS exceeds 0.8 times that variable.
- Place this assertion in the WeighedPredictive branch, after the log-weight spread check. Exercise WeighedPredictiveResults directly, without loops.
