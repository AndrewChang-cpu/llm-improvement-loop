## Goals
- Add instance method `remove` to Image, delegating to the low-level image removal operation.

## Scope
One new Image method, its docstring, and one unit test. Out of scope: ImageCollection.remove, the low-level operation, other models, and documentation pages.

## API contracts
- `remove` is a public instance method on Image, with parameters named as in the low-level operation.
- Parameters in order: force, then noprune. Each is an optional boolean defaulting to false; either may be passed positionally or by keyword.
- The API client call always passes the identifier positionally and force and noprune by keyword, even at default values.
- Return the low-level return value unchanged.
- Unexpected arguments are rejected before any API call.

## Module architecture
- Place the method in the Image class of the images model module, between history and save.
- Keep it a thin delegate: no request building, response handling, or transport details. Reach the API client as other Image methods do.

## Implementation constraints
- Image.remove is the only removal route; add no bypassing path.
- Do not copy the variadic forwarding of ImageCollection.remove or add logic beyond delegation.

## Dependencies
No new imports, packages, or configuration.

## Error handling
Do not catch, wrap, or suppress errors or add validation; API errors propagate unchanged.

## Documentation
- Docstring opens with a one-line summary like the docker rmi command.
- Describe force and noprune as the low-level operation does. List the API error under Raises; Returns is optional.

## Maintainability
Keep the method flake8-clean.

## Compatibility
ImageCollection.remove, the low-level operation, and existing Image methods keep their signatures and behavior.

## Behavioral acceptance criteria
- No arguments: one low-level call with the identifier and force and noprune both false, passed by keyword.
- Setting force or noprune passes its value through; a single positional true sets force.
- A keyword other than force or noprune raises an argument error with no low-level call.
- A server error from the low-level operation reaches the caller unchanged.

## Test requirements
Add one unit test to the existing Image test class, after the history, save, and tag tests, using existing helpers. Its assertions match the no-argument criterion.
