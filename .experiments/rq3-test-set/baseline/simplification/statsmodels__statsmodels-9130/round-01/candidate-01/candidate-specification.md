# GLM input name capture

## Goals

- Expose the names of four optional GLM inputs: offset, exposure, freq_weights, and var_weights, so users can identify which data supplied each weighting input after construction.
- Each name is a read-only property on the GLM model. A pandas Series input reports the Series' own name. Any other present input reports the fixed default for that input. An absent input reports None.

## Scope

- In scope: capturing the four names in the GLM constructor, exposing four read-only properties on the GLM model class, and a shared helper that performs the Series check and array conversion.
- Out of scope: endog and exog name properties, the GLM results class, release notes, and commit or pull-request text.

## Assumptions

- pandas is an existing hard dependency.
- The constructor already converts these four inputs to arrays before calling the base model. Name capture is added alongside that conversion, not in place of it.

## Terminology

- Series input: an input whose type is a pandas Series.
- Default name: 'offset', 'exposure', 'freq_weights', or 'var_weights', matching the input.
- Unnamed Series: a Series whose name is None. Its captured name is None, not the default.

## Workflows

- During construction, resolve each input's name before it is converted to an array:
  - Absent input: None.
  - Series input: the Series' own name, which may be None.
  - Any other input (NumPy array, list, DataFrame, or other): the default name.
- Store each name on the model, then continue the existing construction path unchanged.
- Exposure is converted to an array and then log-transformed as before. Only its name is taken from the original input, not from the log-transformed values.
- Do not change the arrays passed to the base model, the dropping of absent offset or exposure attributes, or fit results.

## Data model

- Four private name slots on the model, one per input, initialized to None at the start of construction and set only when the input is provided. They hold a string or None and are not recomputed later. The public surface is limited to the four properties.

## API contracts

- Four read-only properties on the GLM model class: offset_name, exposure_name, freq_weights_name, and var_weights_name. Each returns its slot and has no setter.
- Return values: None when absent; the Series name (possibly None) for a Series; otherwise the non-empty default name.

## Module architecture

- The Series check and array conversion with name belong in one shared helper in the tools data module (statsmodels/tools/data.py), next to the existing data-input helpers. It takes the input and default name and returns the converted array and the name. For an absent input, it returns no array and a None name.
- The GLM module calls this helper for all four inputs and contains no separate name-resolution logic.
- The four properties live on the GLM model class beside the existing model-level accessors.

## Implementation constraints

- Add no new pandas import to the GLM module; use the shared helper for the Series check.
- Do not add name capture to the results classes.

## Dependencies

- No new dependencies. Use only the existing tools data module and GLM imports.

## Naming

- Property names as listed under API contracts. Default name strings must match exactly.
- Private slots and the helper use the underscore-prefixed private naming of their modules.

## Validation

- The Series check is based on type, not shape or dimension, so a Series of any length or dimension qualifies.
- DataFrame, list, and NumPy array inputs receive the default name.
- Add no new argument validation; invalid inputs go through the existing constructor path.

## Documentation

- Each property docstring states the default name for non-Series inputs and states that the name is None when the input is absent. Do not describe the non-Series case as None.

## Compatibility

- Fit results, internal arrays, absent-attribute behavior, and endog_names and exog_names are unchanged for existing inputs. Existing code without these inputs sees no change.

## Maintainability

- The default-name rule and Series check live in one place so the four inputs cannot diverge.

## Behavioral acceptance criteria

- A named pandas Series offset reports its name from offset_name.
- An unnamed Series for any input reports None.
- NumPy arrays for all four inputs report 'offset', 'exposure', 'freq_weights', and 'var_weights'.
- Lists or a DataFrame report their input's default name.
- An input not provided reports None.
- Fitted parameters are the same with and without these properties.

## Test requirements

- Add GLM tests for named Series, unnamed Series, and NumPy array inputs, asserting default names for arrays. Never assert None for array or list inputs.
- Check that fitted parameters with a Series exposure match those with an array exposure.
- If the helper changes behavior, add a helper test in the tools data tests.
- Use the existing imports and conventions of the GLM and data test modules.
