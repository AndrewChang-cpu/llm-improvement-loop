## Goals
Add instance method `remove` to Image, delegating to the low-level image removal operation.

## Scope
One Image method, its docstring, and one unit test; other removal code stays unchanged.

## Workflows
Remove calls the low-level removal operation with the identifier and both options by keyword.

## API contracts
- Public instance method `remove` on Image. Parameters in order: force, then noprune. Each is an optional boolean, default false, passable positionally or by keyword.
- The low-level call always passes the identifier positionally and force and noprune by keyword, even at defaults.
- Return the low-level return value unchanged.
- Unexpected arguments are rejected by the parameter list before any API call.

## Module architecture
- Place the method in the Image class between history and save.
- Delegate thinly through the API client, like other Image methods.

## Implementation constraints
- Image.remove is the only removal route; add no bypassing path.
- Do not copy the variadic forwarding of ImageCollection.remove.
- No logic beyond delegation, such as request building or response handling.

## Dependencies
No new imports, packages, or configuration.

## Error handling
Do not catch, wrap, suppress, or add validation. API errors propagate unchanged.

## Documentation
- Docstring starts with a one-line summary, like docker rmi.
- Args documents force and noprune as the low-level operation does.
- Raises lists the API error.

## Maintainability
Keep the method flake8-clean.

## Behavioral acceptance criteria
- No arguments: one low-level call with the identifier positional and force and noprune false, by keyword.
- Setting force or noprune passes its value through; a single positional true sets force only.
- A keyword other than force or noprune raises an argument error with no low-level call.
- A server error from the low-level operation reaches the caller unchanged.

## Test requirements
Add one unit test to the existing Image test class, after the history, save, and tag tests, asserting the no-argument criterion.
