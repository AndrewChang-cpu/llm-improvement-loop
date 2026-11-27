# GLM input name capture

## Goals

- Expose on every GLM model the name of each optional weighting input: offset, exposure, freq_weights, and var_weights.
- Each name is a read-only property. A pandas Series reports its own name. Any other present input reports its default name. An absent input reports None.

## Scope

- In scope: capturing the four names in the GLM constructor, four read-only properties on the GLM class, and the shared helper that performs the Series check and array conversion.
- Out of scope: endog and exog names, the GLM results class, release notes, and PR or commit text.

## Assumptions

- pandas is an existing hard dependency.
- The constructor already converts the four inputs to arrays before the base model. Name capture runs alongside that conversion.

## Terminology

- Series input: an input whose type is a pandas Series.
- Default name: 'offset', 'exposure', 'freq_weights', or 'var_weights', matching the input.
- Unnamed Series: a Series whose own name is None. Its name is None, not the default.

## Workflows

- During construction, resolve each input's name before converting it to an array:
  - Absent input: None.
  - Series input: the Series' own name, which may be None.
  - Any other input (NumPy array, list, DataFrame, or other): the default name.
- Store the names, then continue the existing construction path with the converted arrays unchanged.
- Capture exposure's name from the original input, before the log transform.
- Do not change the arrays passed to the base model, the dropping of absent offset or exposure attributes, or fitting results.

## Data model

- Four private name slots, one per input, each None at the start of construction and set only when that input is provided.
- Slots hold a string or None and are not recomputed after construction.

## API contracts

- Four read-only properties: offset_name, exposure_name, freq_weights_name, and var_weights_name. Each returns its slot value and has no setter.
- Return values: absent input gives None; Series gives the Series name, which may be None; any other present input gives its non-empty default name string.

## Module architecture

- Put the Series check, array conversion, and name resolution in one shared helper in statsmodels/tools/data.py, which already holds the pandas type checks. The helper takes the input and default name and returns the converted array and the name.
- The GLM module uses this helper for all four inputs, with no separate name logic.
- The four properties sit on the GLM class beside the existing model-level accessors.

## Implementation constraints

- Do not add a new pandas import to the GLM module.
- Do not add name capture to the results classes.
- Apply the Series check to all four inputs through the helper.

## Dependencies

- No new packages. The GLM module adds one import from statsmodels/tools/data.py.

## Naming

- Property names as listed under API contracts. Default name strings match exactly.
- Private slots and the helper use the underscore-prefixed private naming of the tools and GLM modules.

## Validation

- The Series check uses input type, not shape or dimensionality.
- Add no new argument validation; invalid inputs keep the existing constructor behavior.

## Documentation

- Each property docstring states the default name used for non-Series inputs and that the name is None when the input is absent. Do not describe the non-Series case as returning None.

## Compatibility

- Fitted results, internal arrays, absent-attribute behavior, and endog_names and exog_names are unchanged for existing inputs. Models built without these inputs see no change.

## Behavioral acceptance criteria

- A named pandas Series for offset reports its name from offset_name.
- An unnamed Series for any input reports None for that property.
- NumPy arrays for all four inputs report 'offset', 'exposure', 'freq_weights', and 'var_weights' respectively.
- Lists or a DataFrame for any input report that input's default name.
- A model built without an input reports None for that property.
- Fitted parameters are identical with and without these properties.

## Test requirements

- Add GLM tests for the four properties with named Series, unnamed Series, and NumPy array inputs, asserting default names rather than None for arrays.
- If the helper gains new behavior, add a helper test in the tools data tests.
- Follow existing genmod test conventions.
