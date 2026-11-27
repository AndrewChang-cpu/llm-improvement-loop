Add effective sample size and related importance-weight analytics to WeighedPredictive results

Goals
- Give the result object returned by WeighedPredictive the same self-normalized importance-sampling analytics that Importance already provides: normalized weights, a log normalizer estimate, and the effective sample size (ESS).
- Implement these analytics once, in a mixin shared by Importance and WeighedPredictiveResults, so the two stay consistent.

Scope
- In scope: the shared analytics mixin, its use by Importance and by WeighedPredictiveResults, the change of WeighedPredictiveResults to a frozen dataclass, and the test extension described below.
- Out of scope: changes to how WeighedPredictive draws samples or computes log weights, changes to the internal _predictiveResults type, and any new public helper in the ops package.

Workflows
- A caller obtains a WeighedPredictiveResults object from WeighedPredictive and calls get_ESS with no arguments. The method returns a scalar tensor for non-empty weights.
- ESS definition: for normalized weights w_i (summing to 1), ESS = 1 / sum_i(w_i^2). Compute it in log space (log-sum-exp of twice the log-normalized weights, negated, then exponentiated).
- get_normalized_weights(log_scale=False): subtract the log-sum-exp of the log weights from each log weight. Return the result in log scale when log_scale is true; otherwise return its exponential.
- get_log_normalizer: return the log of the mean of the unnormalized weights, computed as log-sum-exp of the log weights minus the log of the number of weights. The divisor is the number of elements of the weights, not a num_samples attribute.
- Empty input (log_weights has length zero):
  - get_ESS emits a warning with the text "The log_weights list is empty, effective sample size is zero." and returns the number 0.
  - get_normalized_weights emits a warning with the text "The log_weights list is empty. There is nothing to normalize." and returns nothing.
  - get_log_normalizer emits a warning with the text "The log_weights list is empty, can not compute normalizing constant estimate." and returns nothing.
- Importance.get_ESS, get_normalized_weights, and get_log_normalizer keep their current results for non-empty lists, and get the same empty-input behavior.

Data model
- WeighedPredictiveResults is a frozen dataclass with identity-based equality (value equality is disabled). Its fields, in order, are: samples (dict or tuple), log_weights (tensor), guide_log_prob (tensor), and model_log_prob (tensor).
- The result is no longer a tuple. Positional indexing and unpacking are not part of its contract. WeighedPredictive.call and WeighedPredictive.forward construct it using keyword arguments.
- Importance.log_weights is a list of floats or tensors. WeighedPredictiveResults.log_weights is a tensor. The mixin must accept either form: a tensor is used as-is, and a list is converted to a tensor before computation.
- The mixin depends only on log_weights. It must not read num_samples or any other attribute that WeighedPredictiveResults lacks.

API contracts
- A mixin named LogWeightsMixin provides three methods: get_log_normalizer (no arguments), get_normalized_weights (one optional boolean argument, log_scale, default false), and get_ESS (no arguments).
- Importance inherits from both the trace-posterior base and LogWeightsMixin. WeighedPredictiveResults inherits from LogWeightsMixin.
- The declared type of the mixin's log_weights attribute is a list of floats or tensors, or a tensor.
- Return contracts: get_ESS returns a tensor for non-empty input and the number 0 for empty input. get_normalized_weights returns a tensor for non-empty input and nothing for empty input. get_log_normalizer returns a tensor for non-empty input and nothing for empty input.

Module architecture
- Place LogWeightsMixin in pyro/infer/importance.py, next to Importance. Move the three analytics methods from Importance into the mixin. Importance keeps its constructor and trace generation.
- Place the dataclass WeighedPredictiveResults in pyro/infer/predictive.py.
- The ESS formula and empty-input handling live only in the mixin. Do not place ESS logic in predictive.py, pyro/infer/util.py, or pyro/ops.

Dependencies
- predictive.py imports LogWeightsMixin from pyro.infer.importance. importance.py must not import predictive.py, so the dependency direction is predictive to importance only.
- Use only the torch, warnings, typing, and dataclasses standard facilities already used in these modules. Add no third-party dependency.

Naming
- Keep the method names get_ESS, get_normalized_weights, and get_log_normalizer, and the mixin name LogWeightsMixin.
- Any new module-level function must use snake_case, matching the rest of pyro/ops/stats.py. The feature itself adds no new module-level function.

Validation
- Decide emptiness by checking whether the length of log_weights is greater than zero. Do not test the truthiness of log_weights, because a truthiness test on a multi-element tensor raises an error.

Error handling
- Empty input is not an exception. Emit a warning through the standard warnings mechanism and return the empty-input result described in Workflows.
- For empty input, get_ESS must not return infinity or NaN. It must return 0.

Documentation
- Each mixin method has a short docstring in the style of the existing Importance methods.
- Return type annotations are not required on these methods, matching the reference implementation.

Compatibility
- Importance.get_ESS and get_normalized_weights return the same values as before for non-empty lists.
- Importance.get_log_normalizer divides by the number of weights instead of num_samples. The result is identical when the list length equals num_samples.
- WeighedPredictiveResults no longer behaves as a tuple. Code that indexes or unpacks it breaks. Code that reads its named fields keeps working.

Behavioral acceptance criteria
- For a WeighedPredictive result whose guide matches the model, the weights are near uniform and get_ESS is greater than 0.8 times the number of guide samples.
- For a WeighedPredictiveResults object with empty log_weights, get_ESS emits the empty-input warning and returns 0. It never returns infinity.
- Importance.get_ESS on the same weights returns the same value as before the change.
- get_ESS on WeighedPredictiveResults is called with no arguments.

Test requirements
- Extend the existing posterior predictive test with a manual guide in tests/infer/test_predictive.py. Bind the sample count to a named variable, use that variable in the predictive call, and assert that get_ESS with no arguments is greater than 0.8 times that variable, inside the loop that checks the log-weight spread.
- The test must exercise the WeighedPredictiveResults path, not only Importance.
