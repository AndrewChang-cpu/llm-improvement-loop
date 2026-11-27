# GLM input name capture

## Goals

- Expose, on every GLM model, the name of each of the four optional weighting inputs: offset, exposure, freq_weights, and var_weights.
- Each name is a read-only value available through a property. When the input is a pandas Series, the name is the Series' own name. When the input is present but is not a pandas Series, the name is the fixed default for that input. When the input is absent, the name is None.

## Scope

- In scope: capturing the four names in the GLM model constructor, exposing them as four read-only properties on the GLM model class, and the shared helper that performs the Series check and array conversion.
- Out of scope: the endog and exog name properties (pre-existing behavior, unchanged), the GLM results class, release notes, and pull-request or commit-message text.

## Assumptions

- pandas is an existing hard dependency of statsmodels.
- The GLM constructor already converts exposure, offset, freq_weights, and var_weights to arrays before passing them to the base model. The name capture must be added alongside that conversion, not in place of it.

## Terminology

- Series input: an input whose type is a pandas Series.
- Default name: the fixed string 'offset' for offset, 'exposure' for exposure, 'freq_weights' for freq_weights, and 'var_weights' for var_weights.
- Unnamed Series: a Series input whose own name attribute is None. Its captured name is None, not the default name.

## Workflows

- During construction, for each of the four inputs, decide its name before the input is converted to an array:
  - If the input is absent (None), its name is None.
  - If the input is a Series, its name is the Series' own name (which may be None).
  - Otherwise (NumPy array, list, DataFrame, or any other non-Series input), its name is the default name for that input.
- Store each name on the model. Then continue the existing construction path unchanged, using the converted arrays exactly as before.
- Exposure is converted to an array and then log-transformed as before. Its name is captured from the original input, not from the log-transformed values.
- Do not alter the arrays passed to the base model, the dropping of absent offset or exposure attributes, or the result of fitting.

## Data model

- Four private name slots on the model, one per input, each initialized to None at the start of construction and then set only when the corresponding input is provided.
- The slots hold a string or None. They are not recomputed after construction.

## API contracts

- Four read-only properties on the GLM model class: offset_name, exposure_name, freq_weights_name, and var_weights_name.
- Each returns the corresponding slot value and has no setter.
- Return contract per input:
  - Absent input: None.
  - Series input: the Series name, which may be None.
  - Any other present input: the default name for that input (a non-empty string).
- Property names, visibility, and return types must match these rules for every input type.

## Module architecture

- The Series check and the conversion of an input to an array with its name belong in one shared helper in the tools data module (statsmodels/tools/data.py), which already contains the Series check used for this purpose. The helper takes the input and the default name and returns the converted array and the name.
- The GLM module consumes this helper for all four inputs. The GLM module must not contain its own separate name-resolution logic for these inputs.
- The four properties live on the GLM model class, next to the existing model-level accessors.

## Implementation constraints

- Do not add a new pandas import to the GLM module. Use the shared helper for the Series check.
- Do not add name capture to the results classes. The properties are on the model.
- Capture names through the shared helper so that the Series check is applied consistently to all four inputs.

## Dependencies

- No new dependencies. The change uses only the existing tools data module and the existing GLM module imports.

## Naming

- Property names: offset_name, exposure_name, freq_weights_name, var_weights_name.
- Default name strings must match exactly: 'offset', 'exposure', 'freq_weights', 'var_weights'.
- Private slots and the shared helper follow the existing underscore-prefixed private naming in the tools module and the GLM module.

## Validation

- The Series check is based on the input's type, not on its shape or dimensionality.
- A DataFrame, list, or NumPy array input receives the default name, because none of these is a pandas Series.
- No new argument validation is introduced; invalid inputs continue to be handled by the existing constructor path.

## Documentation

- Each of the four property docstrings must state the default name used when the input is not a pandas Series, and must state that the name is None when the input is absent.
- Docstrings must not describe the non-Series case as returning None.

## Compatibility

- Fitting results, the arrays used internally, the absent-attribute behavior, and endog_names and exog_names are unchanged for all existing inputs.
- Existing code that constructs GLM models without these four inputs sees no change.

## Maintainability

- The default-name rule and the Series check live in one place (the shared helper), so the four inputs cannot diverge in behavior.

## Behavioral acceptance criteria

- A GLM model built with a named pandas Series for offset reports that name from offset_name.
- A GLM model built with an unnamed pandas Series for any of the four inputs reports None for that input's name property.
- A GLM model built with NumPy arrays for all four inputs reports 'offset', 'exposure', 'freq_weights', and 'var_weights' from the four properties, respectively.
- A GLM model built with lists or a DataFrame for any input reports that input's default name.
- A GLM model built without one of the four inputs reports None for that input's property.
- The fitted parameters of a model are the same with and without these name properties.

## Test requirements

- Add tests in the GLM test module that check the four properties for named Series inputs, for unnamed Series inputs, and for NumPy array inputs, with the default names asserted for array inputs.
- Tests must not assert None for an array or list input. The default name is the required value for those inputs.
- If the shared helper gains a new behavior, add a test for the helper in the tools data tests.
- Tests use the existing GLM test conventions in the genmod test module.
