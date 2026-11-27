# GLM input name capture

## Goals

- Expose on every GLM model the name of each optional weighting input: offset, exposure, freq_weights, and var_weights.
- Each name is read-only. A pandas Series yields its own name; any other present input yields its default name; an absent input yields None.

## Scope

- In scope: capturing the four names in the GLM constructor, four read-only properties on the GLM model class, and the shared helper.
- Out of scope: endog and exog names, the GLM results class, release notes, and pull-request or commit text.

## Assumptions

- pandas is an existing hard dependency.
- The GLM constructor already converts the four inputs to arrays. Name capture is added alongside that conversion.

## Terminology

- Series input: an input whose type is a pandas Series.
- Default name: 'offset', 'exposure', 'freq_weights', or 'var_weights', matching the input.
- Unnamed Series: a Series whose own name is None. Its captured name is None, not the default.

## Workflows

- During construction, resolve each input's name before converting it to an array:
  - Absent input: None.
  - Series input: the Series' own name, which may be None.
  - Any other input (NumPy array, list, DataFrame, or other): the default name.
- Store each name, then continue the existing construction path unchanged.
- Capture exposure from the original input, not from its log-transformed values.
- Do not alter the arrays passed to the base model, the dropping of absent offset or exposure attributes, or fitting results.

## Data model

- Four private name slots, one per input, initialized to None at the start of construction and set only when that input is provided.
- Slots hold a string or None and are never recomputed after construction.

## API contracts

- Four read-only properties: offset_name, exposure_name, freq_weights_name, and var_weights_name. Each returns its slot value and has no setter.
- Return values: None when the input is absent; the Series name, which may be None, for a Series; the default name, a non-empty string, for any other present input.

## Module architecture

- Place the Series check and array conversion with name in one shared helper in statsmodels/tools/data.py, which already contains the Series check. The helper takes the input and default name and returns the converted array and the name.
- The GLM module uses this helper for all four inputs and has no separate name-resolution logic.
- The four properties live on the GLM model class, next to the existing model-level accessors.

## Implementation constraints

- Do not add a new pandas import to the GLM module.
- Do not add name capture to the results classes.

## Dependencies

- None new. Use only the existing tools data and GLM module imports.

## Naming

- Property names as listed under API contracts. Default name strings must match exactly.
- Private slots and the helper follow existing underscore-prefixed naming in the tools and GLM modules.

## Validation

- The Series check is based on input type, not shape or dimensionality.
- No new argument validation; invalid inputs keep existing constructor behavior.

## Documentation

- Each property docstring must state the default name used for non-Series inputs and that the name is None when the input is absent. Do not describe non-Series inputs as returning None.

## Compatibility

- Fitting results, internal arrays, absent-attribute behavior, and endog_names and exog_names are unchanged. Models built without these inputs see no change.

## Maintainability

- The default-name rule and Series check live in one place, so the four inputs cannot diverge.

## Behavioral acceptance criteria

- A named pandas Series for offset reports its name from offset_name.
- An unnamed Series for any input reports None.
- NumPy arrays for all four inputs report 'offset', 'exposure', 'freq_weights', and 'var_weights' respectively.
- Lists or a DataFrame for any input report that input's default name.
- A model built without an input reports None for that property.
- Fitted parameters are identical with and without these properties.

## Test requirements

- Add GLM tests for the four properties with named Series, unnamed Series, and NumPy array inputs. Assert default names for array inputs, never None.
- If the helper gains new behavior, add a helper test in the tools data tests.
- Follow existing genmod test conventions.
