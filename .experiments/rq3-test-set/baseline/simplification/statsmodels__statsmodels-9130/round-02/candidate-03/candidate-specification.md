# GLM input name capture

## Goals

- Expose on every GLM model the name of each optional weighting input: offset, exposure, freq_weights, and var_weights.
- Each name is read-only: a pandas Series reports its own name, another present input reports the default name, and an absent input reports None.

## Scope

- In scope: capturing the four names in the GLM model constructor, four read-only properties on the GLM model class, and the shared helper that performs the Series check and array conversion.
- Out of scope: endog and exog names, the GLM results class, release notes, and pull-request or commit text.

## Assumptions

- pandas is an existing hard dependency.
- The GLM constructor already converts the four inputs to arrays. Name capture is added alongside that conversion.

## Terminology

- Series input: an input whose type is a pandas Series.
- Default name: 'offset', 'exposure', 'freq_weights', or 'var_weights', matching the input.
- Unnamed Series: a Series whose own name is None. Its captured name is None, not the default.

## Workflows

- During construction, decide each input's name before converting it to an array:
  - Absent input (None): name is None.
  - Series input: name is the Series' own name, which may be None.
  - Any other input (NumPy array, list, DataFrame, or other): name is the default name.
- Exposure's name comes from the original input, not its log-transformed values.
- Leave the converted arrays, the dropping of absent offset or exposure attributes, and fitting results unchanged.

## Data model

- Four private name slots, each None at the start of construction and set only when its input is provided.
- Slots hold a string or None and are not recomputed after construction.

## API contracts

- Four read-only properties: offset_name, exposure_name, freq_weights_name, and var_weights_name. Each returns its slot value and has no setter.
- Return values: None when the input is absent; the Series name, which may be None, for a Series; and the default name, a non-empty string, for any other present input.

## Module architecture

- Implement the Series check, array conversion, and name in one shared helper in statsmodels/tools/data.py. It takes the input and default name and returns the array and name.
- The GLM module uses this helper for all four inputs, with no separate name logic. The four properties live on the GLM model class.

## Implementation constraints

- Do not add a new pandas import to the GLM module, or name capture to the results classes.
- Apply the Series check consistently to all four inputs through the helper.

## Dependencies

- None new; use only existing tools data and GLM module imports.

## Naming

- Property names as listed under API contracts; default name strings must match exactly.
- Private slots and the helper use the existing underscore-prefixed naming.

## Validation

- The Series check depends on input type, not shape or dimensionality.
- No new argument validation; invalid inputs keep the existing constructor behavior.

## Documentation

- Each property docstring states the default name used for non-Series inputs and that the name is None when the input is absent.
- Docstrings must not describe non-Series inputs as returning None.

## Compatibility

- Fitting results, internal arrays, absent-attribute behavior, and endog_names and exog_names are unchanged.
- Models built without these inputs are unaffected.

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

- Add GLM tests for the four properties with named Series, unnamed Series, and NumPy array inputs, asserting default names for arrays, never None.
- If the helper gains new behavior, add a helper test in the tools data tests. Follow existing genmod test conventions.
