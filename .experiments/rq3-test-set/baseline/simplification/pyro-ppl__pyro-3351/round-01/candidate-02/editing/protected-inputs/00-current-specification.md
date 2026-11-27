## Goals
- Give the result object returned by WeighedPredictive the same self-normalized importance-sampling analytics that Importance already provides: normalized weights, a log normalizer estimate, and the effective sample size (ESS).
- Implement these analytics once, in a mixin shared by Importance and WeighedPredictiveResults, so the two stay consistent.

## Scope
- In scope: the shared analytics mixin, its use by Importance and by WeighedPredictiveResults, the change of WeighedPredictiveResults to a frozen dataclass, the same change to the private _predictiveResults container in predictive.py, and the test extension described below.
- Out of scope: changes to how WeighedPredictive draws samples or computes log weights, changes to the bodies of WeighedPredictive.call and WeighedPredictive.forward (they keep their current bodies), and any new public helper in the ops package.

## Workflows
- A caller obtains a WeighedPredictiveResults object from WeighedPredictive and calls get_ESS with no arguments. The method returns a scalar tensor for non-empty weights.
- ESS definition: for normalized weights w_i (summing to 1), ESS = 1 / sum_i(w_i^2). Compute it in log space: take the log-sum-exp of twice the log-normalized weights, negate it, and exponentiate.
- get_normalized_weights(log_scale=False): subtract the log-sum-exp of the log weights from each log weight. Return the result in log scale when log_scale is true; otherwise return its exponential.
- get_log_normalizer: return the log of the mean of the unnormalized weights, computed as the log-sum-exp of the log weights minus the log of their element count. The divisor is the element count of the log weights (the number of elements, which for a one-dimensional weight tensor equals its length), not a num_samples attribute.
- Empty input (log_weights has length zero):
  - get_ESS emits a warning with the text "The log_weights list is empty, effective sample size is zero." and returns the number 0.
  - get_normalized_weights emits a warning with the text "The log_weights list is empty. There is nothing to normalize." and returns nothing.
  - get_log_normalizer emits a warning with the text "The log_weights list is empty, can not compute normalizing constant estimate." and returns nothing.
- Importance.get_ESS, get_normalized_weights, and get_log_normalizer keep their current results for non-empty lists, and get the same empty-input behavior.

## Data model
- WeighedPredictiveResults is a frozen dataclass with identity-based equality (value equality is disabled). Its fields, in order, are: samples (dict or tuple), log_weights (tensor), guide_log_prob (tensor), and model_log_prob (tensor).
- The result is no longer a tuple. Positional indexing and unpacking are not part of its contract. WeighedPredictive.call and WeighedPredictive.forward construct it using keyword arguments.
- _predictiveResults, the private container returned by the internal prediction helpers, is also a frozen dataclass with identity-based equality, replacing its named-tuple form. Its fields, in order, are samples (dict) and trace (a single trace or a list of traces). Callers read its fields by name.
- Importance.log_weights is a list of floats or tensors. WeighedPredictiveResults.log_weights is a tensor. The mixin must accept either form: a tensor is used as-is, and a list is converted to a tensor before computation.
- The mixin depends only on log_weights. It must not read num_samples or any other attribute that WeighedPredictiveResults lacks.

## API contracts
- A mixin named LogWeightsMixin provides three methods: get_log_normalizer (no arguments), get_normalized_weights (one optional boolean argument, log_scale, default false), and get_ESS (no arguments).
- Importance inherits from both the trace-posterior base and LogWeightsMixin. WeighedPredictiveResults inherits from LogWeightsMixin.
- The declared type of the mixin's log_weights attribute is a list of floats or tensors, or a tensor.
- Return contracts: get_ESS returns a tensor for non-empty input and the number 0 for empty input. get_normalized_weights returns a tensor for non-empty input and nothing for empty input. get_log_normalizer returns a tensor for non-empty input and nothing for empty input.

## Module architecture
- Place LogWeightsMixin in pyro/infer/importance.py, next to Importance. Move the three analytics methods from Importance into the mixin. Importance keeps its constructor and trace generation.
- Place the dataclass WeighedPredictiveResults and the private container _predictiveResults in pyro/infer/predictive.py.

## Dependencies
- predictive.py imports LogWeightsMixin from pyro.infer.importance. importance.py must not import predictive.py, so the dependency direction is predictive to importance only.
- Use only the torch and warnings modules already imported in these modules, plus the typing and dataclasses standard-library modules, which the changed modules newly import. Add no third-party dependency.
- In predictive.py, remove the NamedTuple import once no class in that module uses it.

## Naming
- Keep the method names get_ESS, get_normalized_weights, and get_log_normalizer, and the mixin name LogWeightsMixin.
- The feature itself adds no new module-level function.

## Validation
- Decide emptiness by checking whether the length of log_weights is greater than zero. Do not test the truthiness of log_weights, because a truthiness test on a multi-element tensor raises an error.

## Error handling
- Empty input is not an exception. Emit a warning through the standard warnings mechanism and return the empty-input result described in Workflows.
- For empty input, get_ESS must not return infinity or NaN. It must return 0.

## Documentation
- Each mixin method has a short docstring in the style of the existing Importance methods.
- Return type annotations are not required on these methods, matching the reference implementation.

## Maintainability
- The changed modules must pass the repository's lint target, whose black step runs black --check over the code. Formatting must follow black with the repository's configuration.
- Blank-line rule at module level: exactly two blank lines separate the end of one top-level definition (class or function) from the next top-level definition. This applies everywhere in the changed modules, and specifically between the end of the Importance class and the module-level function vectorized_importance_weights that follows it. Removing the three analytics methods from Importance must not leave fewer than two blank lines before that function. After editing, re-check the gap between the class body and that function.
- Remove any import that the change leaves unused.

## Compatibility
- Importance.get_ESS and get_normalized_weights return the same values as before for non-empty lists.
- Importance.get_log_normalizer divides by the element count of the log weights instead of num_samples. The result is identical when the list length equals num_samples.
- WeighedPredictiveResults and _predictiveResults no longer behave as tuples. Code that indexes or unpacks them breaks. Code that reads their named fields keeps working.

## Behavioral acceptance criteria
- For a WeighedPredictive result whose guide matches the model, the weights are near uniform and get_ESS is greater than 0.8 times the number of guide samples.
- For a WeighedPredictiveResults object with empty log_weights, get_ESS emits the empty-input warning and returns 0. It never returns infinity.
- Importance.get_ESS on the same weights returns the same value as before the change.
- get_ESS on WeighedPredictiveResults is called with no arguments.

## Test requirements
- Extend the existing posterior predictive test with a manual guide in tests/infer/test_predictive.py. Bind the sample count to a named variable, use that variable in the predictive call, and assert that get_ESS with no arguments is greater than 0.8 times that variable. The assertion belongs in the WeighedPredictive branch of the test, directly after the existing assertion that the log-weight spread is below 0.6. The test has no loop at that point, so do not place the assertion inside a loop.
- The test must exercise the WeighedPredictiveResults path, not only Importance.
