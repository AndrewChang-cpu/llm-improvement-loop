## Goals
- Add instance method `remove` to the Image model, delegating to the low-level image removal operation so callers can set force and noprune.

## Scope
One new Image method, its docstring, and one unit test. Out of scope: ImageCollection.remove, the low-level operation, other models, and documentation pages.

## Workflows
1. The caller obtains an Image, then invokes remove, optionally with force and/or noprune.
2. The method calls the low-level removal operation with the image identifier and both options by keyword.

## API contracts
- Public instance method `remove` on Image; no other public names.
- Parameters in order: force, then noprune; each optional boolean defaulting to false, passable positionally or by keyword.
- The API client call always passes the image identifier positionally and force and noprune by keyword, even at default values.
- Return the low-level return value unchanged.
- Unexpected arguments are rejected by the parameter list before any API call.

## Module architecture
- Place the method in the Image class of the existing images model module, between history and save.
- Thin delegate reaching the API client the same way other Image methods do, with no logic beyond forwarding, request building, response handling, or transport details.

## Implementation constraints
- Image.remove is the only removal route; add no bypassing path.
- Do not copy the variadic forwarding of ImageCollection.remove.

## Dependencies
No new imports, packages, or configuration.

## Naming
Method `remove`; parameters `force` and `noprune`, matching the low-level operation. Follow sibling removals (volume, node, plugin) for force defaults.

## Error handling
Do not catch, wrap, or suppress errors. API errors propagate unchanged.

## Documentation
- Docstring opens with a one-line summary similar to the docker rmi command.
- Args documents force and noprune as the low-level operation does.
- Raises lists the API error; Returns is optional.

## Maintainability
Keep the method flake8-clean.

## Compatibility
ImageCollection.remove, the low-level operation, and existing Image methods keep their signatures and behavior.

## Behavioral acceptance criteria
- A call with no arguments makes one low-level call with the identifier and both flags false, passed by keyword.
- Setting force or noprune passes its value through; a single positional true sets force only.
- A keyword other than force or noprune raises an argument error at the Image method, with no low-level call.
- API errors reach the caller unchanged.

## Test requirements
Add one unit test in the existing Image test class, following the history and tag tests. Call remove with no arguments on a fake image; assert the low-level call with the identifier and both flags false, by keyword. Use existing helpers.
