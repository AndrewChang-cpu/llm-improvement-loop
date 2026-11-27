## Goals
Add instance method `remove` to Image, delegating to the low-level image removal operation on the API client.

## Scope
One Image method, its docstring, and one unit test. ImageCollection.remove and the low-level operation stay unchanged.

## Workflows
A caller invokes remove on an Image; remove calls the low-level removal operation with the identifier and both options by keyword.

## API contracts
- Public instance method `remove` on Image. Parameters in order: force, then noprune. Each is an optional boolean defaulting to false, passable positionally or by keyword.
- The API client call always passes the identifier positionally and force and noprune by keyword, even at default values.
- Return the low-level return value unchanged.
- Unexpected arguments are rejected by the parameter list before any API call.

## Module architecture
- Place the method in the Image class between history and save.
- Thin delegate via the API client, as other Image methods are, with no request building, response handling, or transport details.

## Implementation constraints
- Image.remove is the only removal route; add no bypassing path.
- Do not copy the variadic forwarding of ImageCollection.remove.
- No logic beyond delegation.

## Dependencies
No new imports, packages, or configuration.

## Error handling
Do not catch, wrap, or suppress errors, or add validation beyond the parameter list. API errors propagate unchanged.

## Documentation
- Docstring opens with a one-line summary, like the docker rmi command.
- Args documents force and noprune as the low-level operation does.
- Raises lists the API error; Returns is optional.

## Maintainability
Keep the method flake8-clean.

## Compatibility
Existing signatures and behavior of related methods stay unchanged.

## Behavioral acceptance criteria
- No arguments: one low-level call with the identifier and force and noprune both false, passed by keyword.
- Setting force or noprune passes its value through; a single positional true sets force only.
- A keyword other than force or noprune raises an argument error with no low-level call.
- A server error from the low-level operation reaches the caller unchanged.

## Test requirements
Add one unit test to the existing Image test class, after the history, save, and tag tests, asserting the no-argument criterion.
