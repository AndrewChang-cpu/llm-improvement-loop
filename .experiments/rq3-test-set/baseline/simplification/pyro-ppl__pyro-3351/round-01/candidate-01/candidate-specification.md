## Goals
- Give WeighedPredictiveResults the same self-normalized importance-sampling analytics that Importance provides: normalized weights, a log normalizer estimate, and effective sample size (ESS).
- Implement these analytics once, in a mixin shared by Importance and WeighedPredictiveResults.

## Scope
- In scope: the shared mixin, its use by Importance and WeighedPredictiveResults, converting WeighedPredictiveResults and the private _predictiveResults container to frozen dataclasses, and the test extension below.
- Out of scope: how WeighedPredictive draws samples or computes log weights, the bodies of WeighedPredictive.call and WeighedPredictive.forward, and any new public helper in the ops package.

## Workflows
- A caller obtains a WeighedPredictiveResults object from WeighedPredictive and calls get_ESS with no arguments. For non-empty weights it returns a scalar tensor.
- ESS for normalized weights w_i (summing to 1) is 1 / sum_i(w_i^2). Compute it in log space: take the log-sum-exp of twice the log-normalized weights, negate it, and exponentiate.
- get_normalized_weights(log_scale=False) subtracts the log-sum-exp of the log weights from each log weight. It returns that result in log scale when log_scale is true, and its exponential otherwise.
- get_log_normalizer returns the log of the mean of the unnormalized weights: the log-sum-exp of the log weights minus the log of their element count. Divide by the element count, not a num_samples attribute.
- Empty input (log_weights has length zero):
  - get_ESS warns with "The log_weights list is empty, effective sample size is zero." and returns the number 0.
  - get_normalized_weights warns with "The log_weights list is empty. There is nothing to normalize." and returns nothing.
  - get_log_normalizer warns with "The log_weights list is empty, can not compute normalizing constant estimate." and returns nothing.
- Importance.get_ESS, get_normalized_weights, and get_log_normalizer keep their results for non-empty lists and get the same empty-input behavior.

## Data model
- WeighedPredictiveResults is a frozen dataclass with identity-based equality (value equality disabled). Its fields, in order: samples (dict or tuple), log_weights (tensor), guide_log_prob (tensor), model_log_prob (tensor).
- It is no longer a tuple; positional indexing and unpacking are not part of its contract. WeighedPredictive.call and WeighedPredictive.forward construct it with keyword arguments.
- _predictiveResults, the private container returned by internal prediction helpers, is also a frozen dataclass with identity-based equality, replacing its named-tuple form. Its fields, in order: samples (dict) and trace (a single trace or a list of traces). Callers read fields by name.
- Importance.log_weights is a list of floats or tensors; WeighedPredictiveResults.log_weights is a tensor. The mixin accepts either: a tensor is used as-is, and a list is converted to a tensor before computation.
- The mixin depends only on log_weights. It must not read num_samples or any other attribute that WeighedPredictiveResults lacks.

## API contracts
- Mixin LogWeightsMixin provides get_log_normalizer (no arguments), get_normalized_weights (one optional boolean, log_scale, default false), and get_ESS (no arguments).
- Importance inherits from the trace-posterior base and LogWeightsMixin. WeighedPredictiveResults inherits from LogWeightsMixin.
- The mixin's log_weights attribute is declared as a list of floats or tensors, or a tensor.
- Returns: get_ESS returns a tensor for non-empty input and the number 0 for empty input. get_normalized_weights and get_log_normalizer return a tensor for non-empty input and nothing for empty input.

## Module architecture
- Place LogWeightsMixin in pyro/infer/importance.py, next to Importance. Move the three analytics methods from Importance into the mixin. Importance keeps its constructor and trace generation.
- Place WeighedPredictiveResults and _predictiveResults in pyro/infer/predictive.py.

## Dependencies
- predictive.py imports LogWeightsMixin from pyro.infer.importance. importance.py must not import predictive.py, so the dependency runs only from predictive to importance.
- Use only the torch and warnings modules already imported in these files, plus the typing and dataclasses standard-library modules, which the changed modules newly import. Add no third-party dependency.
- In predictive.py, remove the NamedTuple import once no class there uses it.

## Naming
- Keep the names get_ESS, get_normalized_weights, get_log_normalizer, and LogWeightsMixin.
- Add no new module-level function.

## Validation
- Decide emptiness by checking whether the length of log_weights is greater than zero. Do not test its truthiness, which raises an error on multi-element tensors.

## Error handling
- Empty input is not an exception. Emit a warning through the warnings module and return the empty-input result above.
- For empty input, get_ESS must never return infinity or NaN; it returns 0.

## Documentation
- Each mixin method has a short docstring in the style of the existing Importance methods.
- Return type annotations are not required, matching the reference.

## Maintainability
- Changed modules must pass the repository lint target: black --check with the repository configuration.
- Blank-line rule: exactly two blank lines separate top-level definitions. After removing the three methods from Importance, keep two blank lines between the end of the Importance class and the module-level function vectorized_importance_weights. Re-check this gap after editing.
- Remove any import the change leaves unused.

## Compatibility
- Importance.get_ESS and get_normalized_weights return the same values as before for non-empty lists.
- Importance.get_log_normalizer divides by the element count of the log weights instead of num_samples. Results match when list length equals num_samples.
- WeighedPredictiveResults and _predictiveResults stop behaving as tuples. Code that indexes or unpacks them breaks; code that reads named fields keeps working.

## Behavioral acceptance criteria
- For a WeighedPredictive result whose guide matches the model, weights are near uniform and get_ESS exceeds 0.8 times the number of guide samples.
- For WeighedPredictiveResults with empty log_weights, get_ESS emits the empty-input warning and returns 0, never infinity.
- Importance.get_ESS on the same weights returns the same value as before the change.
- get_ESS on WeighedPredictiveResults is called with no arguments.

## Test requirements
- In tests/infer/test_predictive.py, extend the existing posterior predictive test that uses a manual guide. Bind the sample count to a named variable, use it in the predictive call, and assert get_ESS with no arguments exceeds 0.8 times that variable. Place the assertion in the WeighedPredictive branch, directly after the existing assertion that the log-weight spread is below 0.6, not inside a loop.
- The test must exercise the WeighedPredictiveResults path, not only Importance.
