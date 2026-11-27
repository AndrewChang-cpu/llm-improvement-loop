# GLM input name capture

## Goals

- Expose the names of the four optional GLM weighting inputs: offset, exposure, freq_weights, and var_weights.
- Each name is a read-only property. For a pandas Series input, the name is the Series' own name. For any other present input, it is the fixed default for that input. For an absent input, it is None.

## Scope

- In scope: capturing the four names in the GLM model constructor, exposing four read-only properties on the GLM model class, and the shared helper that performs the Series check and array conversion.
- Out of scope: endog and exog name properties (unchanged), the GLM results class, release notes, and commit or pull-request text.

## Assumptions

- pandas is an existing hard dependency.
- The GLM constructor already converts exposure, offset, freq_weights, and var_weights to arrays before the base model receives them. Name capture is added alongside that conversion, not in place of it.

## Terminology

- Series input: an input whose type is a pandas Series.
- Default name: 'offset', 'exposure', 'freq_weights', or 'var_weights', matching the input.
- Unnamed Series: a Series whose own name is None. Its captured name is None, not the default.

## Workflows

- During construction, for each of the four inputs, decide its name before array conversion:
  - Absent (None): the name is None.
  - Series: the name is the Series' own name, which may be None.
  - Otherwise (NumPy array, list, DataFrame, or other): the name is the default.
- Store each name on the model, then continue the existing construction path unchanged.
- Exposure is log-transformed as before; its name comes from the original input, not the transformed values.
- Do not alter the arrays passed to the base model, the dropping of absent offset or exposure attributes, or fitting results.

## Data model

- Four private name slots on the model, one per input, initialized to None at the start of construction and set only when the input is provided.
- Slots hold a string or None and are not recomputed after construction.

## API contracts

- Four read-only properties on the GLM model class: offset_name, exposure_name, freq_weights_name, and var_weights_name. None has a setter.
- Each returns its slot value. Absent input gives None; Series input gives the Series name, which may be None; any other present input gives its default name, a non-empty string.
- Property names, visibility, and return types follow these rules for every input type.

## Module architecture

- The Series check and array conversion with name belong in one shared helper in statsmodels/tools/data.py, which already contains the Series check. The helper takes the input and default name and returns the converted array and the name.
- The GLM module consumes this helper for all four inputs and has no separate name-resolution logic.
- The four properties live on the GLM model class, next to the existing model-level accessors.

## Implementation constraints

- Do not add a new pandas import to the GLM module. Use the shared helper for the Series check, applied consistently to all four inputs.
- Do not add name capture to the results classes.

## Dependencies

- None new. Use only the existing tools data module and GLM module imports.

## Naming

- Properties: offset_name, exposure_name, freq_weights_name, var_weights_name.
- Default strings must match exactly: 'offset', 'exposure', 'freq_weights', 'var_weights'.
- Private slots and the helper follow the underscore-prefixed private naming of the tools and GLM modules.

## Validation

- The Series check depends on the input's type, not its shape or dimensionality.
- DataFrame, list, and NumPy array inputs receive the default name.
- Add no new argument validation; invalid inputs keep failing through the existing constructor path.

## Documentation

- Each property docstring states the default name used for non-Series inputs and that the name is None when the input is absent.
- Do not describe the non-Series case as returning None.

## Compatibility

- Fitting results, internal arrays, absent-attribute behavior, and endog_names and exog_names are unchanged for existing inputs.
- Code that builds GLM models without these inputs sees no change.

## Maintainability

- The default-name rule and Series check live in one place, so the four inputs cannot diverge.

## Behavioral acceptance criteria

- A named pandas Series offset is reported by offset_name.
- An unnamed Series for any input reports None for that property.
- NumPy arrays for all four inputs report 'offset', 'exposure', 'freq_weights', and 'var_weights' from their properties.
- Lists or a DataFrame for any input report that input's default name.
- A model built without one of the inputs reports None for that property.
- Fitted parameters are identical with and without these properties.

## Test requirements

- Add GLM tests covering the four properties for named Series, unnamed Series, and NumPy array inputs, asserting default names for arrays.
- Never assert None for array or list inputs.
- If the helper gains new behavior, add a helper test in the tools data tests.
- Follow existing GLM test conventions in the genmod test module.
