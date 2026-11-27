## Goals
- Give WeighedPredictiveResults the same self-normalized importance-sampling analytics that Importance provides: normalized weights, a log normalizer estimate, and effective sample size (ESS).
- Implement these analytics once, in a mixin shared by Importance and WeighedPredictiveResults.

## Scope
- In scope: the shared mixin, its use by Importance and WeighedPredictiveResults, converting WeighedPredictiveResults and the private _predictiveResults container to frozen dataclasses, and the test extension below.
- Out of scope: how WeighedPredictive draws samples or computes log weights, the bodies of WeighedPredictive.call and WeighedPredictive.forward, and any new public helper in the ops package.

## Workflows
- A caller obtains a WeighedPredictiveResults object from WeighedPredictive and calls get_ESS with no arguments. For non-empty weights it returns a scalar tensor.
- ESS for normalized weights w_i (summing to 1) is 1 / sum_i(w_i^2). Compute it in log space: take the log-sum-exp of twice the log-normalized weights, negate it, and exponentiate.
- get_normalized_weights(log_scale=False) subtracts the log-sum-exp of the log weights from each log weight. Return that result when log_scale is true; otherwise return its exponential.
- get_log_normalizer returns the log of the mean of the unnormalized weights: the log-sum-exp of the log weights minus the log of their element count. Use the element count of log_weights, not a num_samples attribute.
- Empty input (log_weights has length zero):
  - get_ESS warns "The log_weights list is empty, effective sample size is zero." and returns the number 0.
  - get_normalized_weights warns "The log_weights list is empty. There is nothing to normalize." and returns nothing.
  - get_log_normalizer warns "The log_weights list is empty, can not compute normalizing constant estimate." and returns nothing.
- Importance keeps its current results for non-empty lists and gets the same empty-input behavior.

## Data model
- WeighedPredictiveResults is a frozen dataclass with identity-based equality (generated value equality is disabled). Fields in order: samples (dict or tuple), log_weights (tensor), guide_log_prob (tensor), model_log_prob (tensor).
- It is no longer a tuple; positional indexing and unpacking are not part of its contract. WeighedPredictive.call and WeighedPredictive.forward construct it with keyword arguments.
- _predictiveResults, the private container returned by internal prediction helpers, is also a frozen dataclass with identity-based equality, replacing its named-tuple form. Fields in order: samples (dict) and trace (a single trace or a list of traces). Callers read fields by name.
- Importance.log_weights is a list of floats or tensors; WeighedPredictiveResults.log_weights is a tensor. The mixin accepts both: it uses a tensor as-is and converts a list to a tensor before computing.
- The mixin depends only on log_weights. It must not read num_samples or any other attribute that WeighedPredictiveResults lacks.

## API contracts
- LogWeightsMixin provides get_log_normalizer (no arguments), get_normalized_weights (one optional boolean log_scale, default false), and get_ESS (no arguments).
- Importance inherits from the trace-posterior base and LogWeightsMixin. WeighedPredictiveResults inherits from LogWeightsMixin.
- The mixin's declared log_weights type is a list of floats or tensors, or a tensor.
- get_ESS returns a tensor for non-empty input and the number 0 for empty input. get_normalized_weights and get_log_normalizer return a tensor for non-empty input and nothing for empty input.

## Module architecture
- Place LogWeightsMixin in pyro/infer/importance.py next to Importance. Move the three analytics methods from Importance into it. Importance keeps its constructor and trace generation.
- Place WeighedPredictiveResults and _predictiveResults in pyro/infer/predictive.py.

## Dependencies
- predictive.py imports LogWeightsMixin from pyro.infer.importance. importance.py must not import predictive.py.
- Use only the torch and warnings modules already imported in these modules, plus the typing and dataclasses standard-library modules. Add no third-party dependency.
- Remove the NamedTuple import from predictive.py once nothing in that module uses it.

## Naming
- Keep the names get_ESS, get_normalized_weights, get_log_normalizer, and LogWeightsMixin. Add no new module-level function.

## Validation
- Test emptiness by checking whether the length of log_weights is greater than zero, not its truthiness, since truthiness of a multi-element tensor raises an error.

## Error handling
- Empty input is not an exception. Emit a warning through the standard warnings mechanism and return the result described in Workflows.
- For empty input, get_ESS must return 0, never infinity or NaN.

## Documentation
- Each mixin method has a short docstring in the style of the existing Importance methods. Return type annotations are not required, matching the reference.

## Maintainability
- Changed modules must pass the lint target: black --check with the repository configuration.
- Keep exactly two blank lines between the end of the Importance class and the module-level function vectorized_importance_weights that follows it. Removing the three methods must not reduce this gap; re-check after editing.
- Remove any import the change leaves unused.

## Compatibility
- Importance.get_ESS and get_normalized_weights return the same values as before for non-empty lists.
- Importance.get_log_normalizer divides by the element count of log_weights instead of num_samples; results are identical when the two match.
- WeighedPredictiveResults and _predictiveResults stop behaving as tuples. Code that indexes or unpacks them breaks; code reading named fields keeps working.

## Behavioral acceptance criteria
- For a WeighedPredictive result whose guide matches the model, weights are near uniform and get_ESS exceeds 0.8 times the number of guide samples.
- WeighedPredictiveResults with empty log_weights: get_ESS emits the empty-input warning and returns 0, never infinity.
- Importance.get_ESS on the same weights returns the same value as before the change.

## Test requirements
- In tests/infer/test_predictive.py, extend the existing posterior predictive test with a manual guide. Bind the sample count to a named variable, use that variable in the predictive call, and assert that get_ESS with no arguments exceeds 0.8 times that variable.
- Place this assertion in the WeighedPredictive branch, directly after the existing assertion that the log-weight spread is below 0.6. That branch has no loop, so do not place the assertion inside a loop.
- The test must exercise the WeighedPredictiveResults path, not only Importance.
