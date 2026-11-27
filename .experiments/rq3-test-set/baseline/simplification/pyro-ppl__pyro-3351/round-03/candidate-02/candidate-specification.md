## Goals
- Give WeighedPredictiveResults the normalized weights, log normalizer, and effective sample size (ESS) that Importance provides.

## Scope
- In scope: the mixin, its use by both classes, frozen dataclasses for both result containers, and the test extension.
- Out of scope: WeighedPredictive sampling and log-weight computation, the bodies of WeighedPredictive.call and forward, and new ops helpers.

## Workflows
- A caller obtains a WeighedPredictiveResults from WeighedPredictive and calls get_ESS with no arguments; for non-empty weights it returns a scalar tensor.
- ESS equals 1 / sum_i(w_i^2) for normalized weights w_i summing to 1. Compute it in log space: exponentiate the negated log-sum-exp of twice the log-normalized weights.
- get_normalized_weights(log_scale=False) subtracts the log-sum-exp of the log weights from each log weight. Return that result when log_scale is true; otherwise return its exponential.
- get_log_normalizer returns the log of the mean of the unnormalized weights: the log-sum-exp of the log weights minus the log of their element count.
- Empty input (log_weights has length zero) is not an exception. Warn, using the warnings module, and return:
  - get_ESS warns "The log_weights list is empty, effective sample size is zero." and returns the number 0, never infinity or NaN.
  - get_normalized_weights warns "The log_weights list is empty. There is nothing to normalize." and returns nothing.
  - get_log_normalizer warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns nothing.

## Data model
- WeighedPredictiveResults is a frozen dataclass with identity-based equality (generated value equality disabled). Fields in order: samples (dict or tuple), log_weights, guide_log_prob, and model_log_prob (tensors). WeighedPredictive.call and forward pass them as keyword arguments.
- _predictiveResults, a private container from prediction helpers, is a frozen dataclass with identity-based equality. Fields in order: samples (dict) and trace (trace or list of traces). Callers read fields by name.
- Importance.log_weights is a list of floats or tensors; WeighedPredictiveResults.log_weights is a tensor. The mixin accepts both, converting a list to a tensor before computing.
- The mixin depends only on log_weights. It must not read num_samples or any other attribute WeighedPredictiveResults lacks.

## API contracts
- LogWeightsMixin provides get_log_normalizer (no arguments), get_normalized_weights (one optional boolean log_scale, default false), and get_ESS (no arguments). Its log_weights parameter accepts a list of floats or tensors, or a tensor.
- Importance inherits from the trace-posterior base and LogWeightsMixin. WeighedPredictiveResults inherits from LogWeightsMixin.
- Return types: a tensor, or 0 (get_ESS) or nothing (others) on empty input.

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
- Test emptiness by checking whether the length of log_weights is greater than zero, not its truthiness, because a multi-element tensor raises on truth tests.

## Documentation
- Each mixin method has a short docstring matching the existing Importance style.

## Maintainability
- Changed modules must pass black --check with the repository configuration.
- Keep exactly two blank lines between the Importance class and vectorized_importance_weights.
- Remove any import the change leaves unused.

## Compatibility
- Importance.get_ESS and get_normalized_weights return the same values as before for non-empty lists.
- Importance.get_log_normalizer divides by the element count of log_weights, not num_samples.
- WeighedPredictiveResults and _predictiveResults stop behaving as tuples. Code that indexes or unpacks them breaks; code reading named fields keeps working.

## Behavioral acceptance criteria
- For a WeighedPredictive result with a guide matching the model, weights are near uniform and get_ESS exceeds 0.8 times the guide sample count.

## Test requirements
- In tests/infer/test_predictive.py, add a manual guide to the existing posterior predictive test. Bind the sample count to a variable, pass it to the predictive call, and assert get_ESS with no arguments exceeds 0.8 times it.
- Put the assertion in the WeighedPredictive branch, right after the existing log-weight spread check below 0.6; that branch has no loop.
- The test must exercise the WeighedPredictiveResults path, not only Importance.
