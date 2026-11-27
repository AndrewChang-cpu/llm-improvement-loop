## Goals
- Add an instance method `remove` to the Image model that deletes the image by delegating to the low-level image removal operation on the API client.
- Let callers set force and noprune without using the API client.

## Scope
In scope: the Image method, its docstring, and one unit test. Out of scope: ImageCollection.remove and the low-level operation.

## Workflows
1. A caller obtains an Image object, for example from images.get or images.list.
2. The caller invokes remove, optionally setting force and/or noprune.
3. The method calls the low-level removal operation with the image identifier and both options passed by keyword.

## API contracts
- Public name: `remove`, an instance method on Image; no other public names.
- Parameters in order: force, then noprune; each an optional boolean defaulting to false, passable positionally or by keyword. No variadic parameters.
- The low-level call always passes the image identifier positionally and force and noprune by keyword, even at default values.
- Return value: the low-level return value, unchanged.
- Unknown arguments raise an argument error before any API call.

## Module architecture
- Place the method in the Image class of the existing images model module, between history and save.
- Thin delegate: it builds no request parameters, handles no response, and contains no transport or HTTP details.
- Reach the API client through the same access path the other Image methods use.

## Implementation constraints
- The Image method is the only removal route; add no helper or other path that bypasses the API client.
- Do not copy the variadic forwarding used by ImageCollection.remove.
- Keep the method short, with no logic beyond delegation.

## Dependencies
No new imports, packages, or configuration.

## Naming
Method `remove`; parameters named `force` and `noprune`, as in the low-level operation. Follow sibling removals (volume, node, plugin) in naming force with a default.

## Error handling
Do not catch, wrap, or suppress errors. API errors propagate unchanged. Add no validation beyond the parameter list; do not re-validate the image identifier.

## Documentation
- Docstring opens with a one-line summary, similar to the docker rmi command.
- Args documents force and noprune as the low-level operation does.
- Raises section lists the API error. A Returns section is optional.

## Maintainability
Keep the method flake8-clean.

## Compatibility
ImageCollection.remove, the low-level operation, and existing Image methods keep their signatures and behavior.

## Behavioral acceptance criteria
- With no arguments, remove makes one low-level call with the object's identifier and force and noprune both false, passed by keyword.
- Setting force or noprune passes its value through; a single positional true sets force only.
- A keyword other than force or noprune raises an argument error with no low-level call.
- A server error from the low-level operation reaches the caller unchanged.

## Test requirements
Add one unit test in the existing Image test class, following the history, save, and tag tests. It calls remove with no arguments on a fake image and asserts the low-level call with the identifier and both flags false, passed by keyword. Use existing test helpers; add none.
