## Goals
- Add an instance method `remove` to the Image model that deletes the represented image by delegating to the low-level image removal operation on the API client.
- Let callers set force and noprune without using the API client.

## Scope
In scope: one new Image method, its docstring, and one unit test. Out of scope: ImageCollection.remove, the low-level operation, other models, Image listing or lookup, and documentation pages.

## Workflows
1. A caller obtains an Image object, for example from images.get or images.list.
2. The caller invokes remove, optionally setting force and/or noprune.
3. The method calls the low-level removal operation with the image identifier and both options passed by keyword.
4. API errors propagate to the caller unchanged.

## API contracts
- Public name: `remove`, an instance method on Image; no other public names.
- Parameters, in order: force, then noprune; each an optional boolean defaulting to false. No variadic parameters. Callers may pass them positionally or by keyword.
- The API client call always passes the image identifier positionally and force and noprune by keyword, even at default values.
- Return value: the low-level return value, unchanged.
- Other arguments are rejected by the parameter list with an argument error at the Image method, before any API call.

## Module architecture
- Place the method in the Image class of the existing images model module, between history and save (alphabetical order: history, remove, save, tag).
- Thin delegate: no request parameters built, no response handling, no transport or HTTP details.
- Reach the API client through the same access path the other Image methods use.

## Implementation constraints
- The Image method is the only removal route; add no helper or path that bypasses the API client.
- Do not copy the variadic forwarding of ImageCollection.remove.
- Keep the method short, with no logic beyond delegation.

## Dependencies
No new imports, packages, or configuration.

## Naming
Method `remove`; parameters exactly `force` and `noprune`, as in the low-level operation. Sibling removals (volume, node, plugin) name force with a default; follow that.

## Error handling
Do not catch, wrap, or suppress errors; API errors propagate unchanged. The method adds no validation beyond its parameter list, and the image identifier is not re-validated.

## Documentation
- Docstring opens with a one-line summary, similar to the docker rmi command.
- Args documents force and noprune as the low-level operation does.
- Raises section lists the API error. A Returns section is optional.

## Maintainability
Keep the method flake8-clean.

## Compatibility
ImageCollection.remove, the low-level operation, and existing Image methods keep their signatures and behavior.

## Behavioral acceptance criteria
- Calling remove with no arguments makes one low-level removal call with the object's identifier and force and noprune both false, passed by keyword.
- Setting force or noprune passes its value through; a single positional true sets force only.
- A keyword other than force or noprune raises an argument error at the Image method, with no low-level call.
- A server error from the low-level operation reaches the caller unchanged.

## Test requirements
Recommended: add one unit test in the existing Image test class, following the history, save, and tag tests. It calls remove with no arguments on a fake image and asserts the low-level call with the identifier and both flags false, passed by keyword. Use existing test helpers and add none.
