# GLM input name capture

## Goals

- Expose on every GLM model the name of each optional weighting input: offset, exposure, freq_weights, and var_weights.
- Each name is a read-only property. For a pandas Series, the name is the Series' own name. For any other present input, it is the fixed default name. For an absent input, it is None.

## Scope

- In scope: capturing the four names in the GLM model constructor, four read-only properties on the GLM model class, and the shared helper that performs the Series check and array conversion.
- Out of scope: endog and exog name properties, the GLM results class, release notes, and pull-request or commit text.

## Assumptions

- pandas is an existing hard dependency.
- The GLM constructor already converts exposure, offset, freq_weights, and var_weights to arrays before passing them to the base model. Name capture is added alongside that conversion, not in place of it.

## Terminology

- Series input: an input whose type is a pandas Series.
- Default name: 'offset', 'exposure', 'freq_weights', or 'var_weights', matching the input.
- Unnamed Series: a Series whose own name is None. Its captured name is None, not the default.

## Workflows

- During construction, decide each input's name before converting it to an array:
  - Absent input (None): name is None.
  - Series input: name is the Series' own name, which may be None.
  - Any other input (NumPy array, list, DataFrame, or other): name is the default name.
- Store each name on the model, then continue the existing construction path unchanged, using the converted arrays as before.
- Exposure is captured from the original input, not from its log-transformed values.
- Do not alter the arrays passed to the base model, the dropping of absent offset or exposure attributes, or fitting results.

## Data model

- Four private name slots on the model, one per input, each initialized to None at the start of construction and set only when that input is provided.
- Slots hold a string or None and are not recomputed after construction.

## API contracts

- Four read-only properties: offset_name, exposure_name, freq_weights_name, var_weights_name. Each returns its slot value and has no setter.
- Return values per input:
  - Absent: None.
  - Series: the Series name, which may be None.
  - Any other present input: the default name, a non-empty string.

## Module architecture

- Put the Series check and array conversion with name in one shared helper in statsmodels/tools/data.py, which already contains the Series check used for this purpose. The helper takes the input and the default name and returns the converted array and the name.
- The GLM module uses this helper for all four inputs and has no separate name-resolution logic.
- The four properties live on the GLM model class, next to the existing model-level accessors.

## Implementation constraints

- Do not add a new pandas import to the GLM module.
- Do not add name capture to the results classes.
- Apply the Series check consistently to all four inputs through the helper.

## Dependencies

- None new. The change uses only the existing tools data module and GLM module imports.

## Naming

- Property names as listed under API contracts.
- Default name strings must match exactly.
- Private slots and the helper follow existing underscore-prefixed private naming in the tools and GLM modules.

## Validation

- The Series check is based on input type, not shape or dimensionality.
- DataFrame, list, and NumPy array inputs receive the default name.
- No new argument validation; invalid inputs keep the existing constructor behavior.

## Documentation

- Each property docstring must state the default name used when the input is not a Series, and that the name is None when the input is absent.
- Docstrings must not describe the non-Series case as returning None.

## Compatibility

- Fitting results, internal arrays, absent-attribute behavior, and endog_names and exog_names are unchanged for existing inputs.
- Code that builds GLM models without these inputs sees no change.

## Maintainability

- The default-name rule and Series check live in one place, so the four inputs cannot diverge.

## Behavioral acceptance criteria

- A named pandas Series for offset reports its name from offset_name.
- An unnamed Series for any input reports None for that property.
- NumPy arrays for all four inputs report 'offset', 'exposure', 'freq_weights', and 'var_weights' respectively.
- Lists or a DataFrame for any input report that input's default name.
- A model built without an input reports None for that property.
- Fitted parameters are identical with and without these properties.

## Test requirements

- Add GLM tests checking the four properties for named Series, unnamed Series, and NumPy array inputs. Assert default names for array inputs, never None.
- If the helper gains new behavior, add a helper test in the tools data tests.
- Follow existing genmod test conventions.
