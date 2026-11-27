## Goals
- Give WeighedPredictiveResults the ESS, normalized-weight, and log-normalizer analytics that Importance has, in one shared mixin.

## Scope
- Out of scope: WeighedPredictive sampling, log-weight computation, call and forward bodies, and new ops helpers.

## Workflows
- For normalized weights w_i summing to 1, ESS is 1 / sum(w_i^2). In log space, compute it as the exponential of the negated log-sum-exp of twice the log-normalized weights.
- get_normalized_weights(log_scale=False) returns each log weight minus the log-sum-exp of all log weights; with log_scale false, exponentiate that.
- get_log_normalizer returns the log-sum-exp of log weights minus the log of their element count.
- Empty input is not an exception. Warn and return:
  - get_ESS warns "The log_weights list is empty, effective sample size is zero." and returns 0, never infinity or NaN.
  - get_normalized_weights warns "The log_weights list is empty. There is nothing to normalize." and returns nothing.
  - get_log_normalizer warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns nothing.

## Data model
- WeighedPredictiveResults: frozen dataclass, identity-based equality. Fields in order: samples (dict or tuple), log_weights, guide_log_prob, model_log_prob (tensors). WeighedPredictive passes keyword arguments.
- _predictiveResults: frozen dataclass, identity-based equality. Fields in order: samples (dict), trace (trace or list of traces).
- Importance.log_weights may be floats or tensors in a list; the mixin converts lists first and reads only log_weights.

## API contracts
- LogWeightsMixin provides get_log_normalizer and get_ESS (no arguments), and get_normalized_weights (optional boolean log_scale, default false).
- Importance inherits from the trace-posterior base and LogWeightsMixin. WeighedPredictiveResults inherits from LogWeightsMixin.
- get_ESS returns a scalar tensor, or 0 when empty. The other two return a tensor, or nothing when empty.

## Module architecture
- Put LogWeightsMixin in pyro/infer/importance.py beside Importance, moving the three analytics methods there; Importance keeps its constructor and trace generation.
- Put WeighedPredictiveResults and _predictiveResults in pyro/infer/predictive.py.

## Dependencies
- predictive.py imports LogWeightsMixin from pyro.infer.importance; importance.py must not import predictive.py.
- Use only already-imported modules plus typing and dataclasses; add no third-party dependency. Remove the NamedTuple import from predictive.py once unused.

## Validation
- Test emptiness by log_weights length, not truthiness, which raises for multi-element tensors.

## Documentation
- Each mixin method gets a short docstring matching the existing Importance style.

## Maintainability
- Changed modules must pass black --check, keeping exactly two blank lines between Importance and vectorized_importance_weights. Remove imports left unused.

## Compatibility
- Importance.get_ESS and get_normalized_weights keep their values for non-empty lists. Importance.get_log_normalizer divides by the element count of log_weights, not num_samples.
- Both result classes are no longer tuples: indexing and unpacking break; named fields work.

## Behavioral acceptance criteria
- For a WeighedPredictive result with a matching guide, weights are near uniform and get_ESS exceeds 0.8 times the guide sample count.

## Test requirements
- In tests/infer/test_predictive.py, add a manual guide to the existing posterior predictive test. Bind the sample count to a variable, pass it to the predictive call, and assert get_ESS exceeds 0.8 times that variable.
- Put the assertion in the WeighedPredictive branch, directly after the log-weight spread check below 0.6, with no loop.
- The test must exercise WeighedPredictiveResults, not only Importance.
