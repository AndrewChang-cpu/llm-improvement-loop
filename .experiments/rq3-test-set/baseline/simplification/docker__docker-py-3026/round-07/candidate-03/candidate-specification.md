## Goals
Add `remove` to Image, delegating to the API client's low-level image removal operation.

## Scope
One Image method, its docstring, and one unit test; leave ImageCollection.remove and the low-level operation unchanged.

## API contracts
- Public `remove` method on Image with optional boolean parameters force, then noprune, defaulting to false and passable positionally or by keyword.
- The low-level call always passes the identifier positionally and force and noprune by keyword, even at defaults.
- Return the low-level return value unchanged.
- Reject arguments outside the parameter list before any API call.

## Module architecture
- Place the method in Image between history and save.
- Thin delegate through the API client; no request building, response handling, or transport details.

## Implementation constraints
- Image.remove is the only removal route; add no bypassing path.
- Do not copy the variadic forwarding of ImageCollection.remove.

## Dependencies
No new imports, packages, or configuration.

## Error handling
Do not catch, wrap, or suppress errors.

## Documentation
- Docstring opens with a one-line summary like docker rmi's.
- Args documents force and noprune; Raises lists the API error; Returns is optional.

## Maintainability
Keep the method flake8-clean.

## Behavioral acceptance criteria
- No arguments: one low-level call with the identifier, both flags false, passed by keyword.
- Force or noprune passes its value through; one positional true sets force only.
- A keyword other than force or noprune raises an argument error with no low-level call.
- A server error from the low-level operation reaches the caller unchanged.

## Test requirements
Add one Image unit test after the history, save, and tag tests, asserting the no-argument criterion.
