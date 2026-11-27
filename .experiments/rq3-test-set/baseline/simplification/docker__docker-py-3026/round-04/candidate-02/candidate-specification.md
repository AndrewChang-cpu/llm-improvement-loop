## Goals
- Add instance method `remove` to the Image model, delegating to the low-level image removal operation with force and noprune options.

## Scope
One new Image method, its docstring, and one unit test. Out of scope: ImageCollection.remove, the low-level operation, other models, image listing or lookup, and documentation pages.

## Workflows
1. A caller invokes remove on an Image, optionally with force and/or noprune.
2. The method calls the low-level removal operation with the image identifier and both options by keyword.

## API contracts
- Public name: `remove`, an instance method on Image; no other public names.
- Parameters in order: force, then noprune; each optional boolean defaulting to false, passable positionally or by keyword.
- The API client call always passes the identifier positionally and force and noprune by keyword, even at default values.
- Return the low-level return value unchanged.
- Unexpected arguments are rejected by the parameter list before any API call.

## Module architecture
- Place the method in the Image class of the existing images model module, between history and save.
- Thin delegate: no request building, response handling, or transport details.
- Reach the API client the way other Image methods do.

## Implementation constraints
- Image.remove is the only removal route; add no bypass.
- Do not copy the variadic forwarding of ImageCollection.remove.

## Dependencies
No new imports, packages, or configuration.

## Naming
Parameters exactly `force` and `noprune`, matching the low-level operation. Follow sibling removals (volume, node, plugin) for force defaults.

## Error handling
Do not catch, wrap, suppress, or add validation beyond the parameter list. API errors propagate unchanged.

## Documentation
- One-line summary docstring, like the docker rmi command.
- Args documents force and noprune as the low-level operation does; Raises lists the API error. Returns is optional.

## Maintainability
Keep the method flake8-clean.

## Compatibility
ImageCollection.remove, the low-level operation, and existing Image methods keep their signatures and behavior.

## Behavioral acceptance criteria
- No arguments: one low-level call with the identifier and force and noprune both false, passed by keyword.
- Force or noprune passes its value through; a single positional true sets force only.
- A keyword other than force or noprune raises an argument error before any low-level call.
- A server error from the low-level operation reaches the caller unchanged.

## Test requirements
One unit test in the existing Image test class, after the history, save, and tag tests: call remove with no arguments on a fake image and assert the low-level call with the identifier and both flags false, by keyword. Use existing helpers.
