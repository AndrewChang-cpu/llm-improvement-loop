## Goals
- Add instance method `remove` to the Image model, delegating deletion to the low-level image removal operation on the API client.
- Let callers set force and noprune without using the API client.

## Scope
Scope: one new Image method, its docstring, and one unit test. Out of scope: ImageCollection.remove, the low-level operation, other models, image listing or lookup, and documentation pages.

## Workflows
1. A caller obtains an Image object, for example from images.get.
2. The caller invokes remove, optionally with force and/or noprune.
3. The method calls the low-level removal operation with the image identifier and both options by keyword.

## API contracts
- Public name: `remove`, an instance method on Image; no other public names.
- Parameters in order: force, then noprune; each optional boolean defaulting to false. Callers may pass them positionally or by keyword.
- The API client call always passes the image identifier positionally and force and noprune by keyword, even at default values.
- Return the low-level return value unchanged.
- Unexpected arguments are rejected by the parameter list with an argument error before any API call.

## Module architecture
- Place the method in the Image class of the existing images model module, between history and save.
- Thin delegate: no request building, response handling, or transport details.
- Reach the API client through the same access path the other Image methods use.

## Implementation constraints
- Image.remove is the only removal route; add no bypassing path.
- Do not copy the variadic forwarding of ImageCollection.remove.
- No logic beyond delegation.

## Dependencies
No new imports, packages, or configuration.

## Naming
Method `remove`; parameters exactly `force` and `noprune`, as in the low-level operation. Follow sibling removals (volume, node, plugin) for force defaults.

## Error handling
Do not catch, wrap, or suppress errors, and add no validation beyond the parameter list. API errors propagate unchanged.

## Documentation
- Docstring opens with a one-line summary, similar to the docker rmi command.
- Args documents force and noprune as the low-level operation does.
- List the API error under Raises; Returns is optional.

## Maintainability
Keep the method flake8-clean.

## Compatibility
ImageCollection.remove, the low-level operation, and existing Image methods keep their signatures and behavior.

## Behavioral acceptance criteria
- Calling remove with no arguments makes one low-level removal call with the identifier and force and noprune both false, passed by keyword.
- Setting force or noprune passes its value through; a single positional true sets force only.
- A keyword other than force or noprune raises an argument error at the Image method, with no low-level call.
- A server error from the low-level operation reaches the caller unchanged.

## Test requirements
Add one unit test in the existing Image test class, following the history, save, and tag tests. Call remove with no arguments on a fake image; assert the low-level call with the identifier and both flags false, by keyword. Use existing helpers.
