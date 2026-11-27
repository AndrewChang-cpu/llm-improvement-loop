## Goals
- Add an Image instance method `remove` that deletes the image by delegating to the low-level image removal operation on the API client.
- Let callers set force and noprune without using the API client.

## Scope
One new Image method, its docstring, and one unit test. Out of scope: ImageCollection.remove, the low-level operation, other models, and documentation pages.

## Workflows
1. A caller obtains an Image object.
2. The caller invokes remove, optionally setting force and/or noprune.
3. The method calls the low-level removal operation with the image identifier and both options passed by keyword.

## API contracts
- Public name: `remove`, an instance method on Image; no other public names.
- Parameters in order: force, then noprune; each an optional boolean defaulting to false. No variadic parameters. Callers may pass them positionally or by keyword.
- The API client call always passes the image identifier positionally and force and noprune by keyword, even at default values.
- Return value: the low-level return value, unchanged.
- Unknown keyword arguments raise an argument error at the Image method, before any API call.

## Module architecture
- Place the method in the Image class of the existing images model module, between history and save.
- Thin delegate: build no request parameters and handle no responses.
- Reach the API client through the same access path the other Image methods use.

## Implementation constraints
- The Image method is the only removal route; add no helper or path that bypasses the API client.
- Do not copy the variadic forwarding of ImageCollection.remove.

## Dependencies
No new imports, packages, or configuration.

## Naming
Method `remove`; parameters exactly `force` and `noprune`, as in the low-level operation. Follow sibling removals (volume, node, plugin) for force defaults.

## Error handling
Do not catch, wrap, or suppress errors; API errors propagate unchanged. Add no validation beyond the parameter list; do not re-validate the image identifier.

## Documentation
- Docstring opens with a one-line summary, similar to the docker rmi command.
- Args documents force and noprune as the low-level operation does.
- Raises section lists the API error; Returns is optional.

## Maintainability
Keep the method flake8-clean.

## Compatibility
Existing signatures and behavior, including ImageCollection.remove, stay unchanged.

## Behavioral acceptance criteria
- remove with no arguments makes one low-level call with the identifier and force and noprune both false, passed by keyword.
- Passing force or noprune passes its value through; a single positional true sets force only.
- An unknown keyword raises an argument error at the Image method, with no low-level call.
- A server error from the low-level operation reaches the caller unchanged.

## Test requirements
Recommended: one unit test in the existing Image test class, following the history, save, and tag tests. It calls remove with no arguments on a fake image and asserts the low-level call with the identifier and both flags false, passed by keyword. Use existing test helpers; add none.
