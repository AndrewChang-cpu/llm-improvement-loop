## Goals
- Add an instance method `remove` to the Image model that deletes this image by delegating to the low-level image removal operation on the API client.
- Expose force and noprune on the model method so callers need not use the API client.

## Scope
In scope: one Image instance method, its docstring, and one unit test. Out of scope: ImageCollection.remove, the low-level operation, other models, listing or lookup, and documentation pages.

## Workflows
1. A caller obtains an Image object and invokes remove, optionally setting force and/or noprune.
2. The method calls the low-level removal operation with the image identifier and both options, passed by keyword, and returns its result unchanged.
3. API errors propagate to the caller without retry or suppression.

## API contracts
- New public name: `remove`, an instance method on Image.
- Parameters, in order: force, then noprune. Each is optional, boolean, and defaults to false. No variadic positional or keyword catch-all parameters.
- Callers may pass them positionally (force first) or by keyword.
- The API client call passes the image identifier positionally and force and noprune by keyword, always, even at default values.
- Return value: whatever the low-level operation returns, unchanged.
- Any other argument raises an argument error at the Image method, before any API call.

## Module architecture
- Place the method inside the Image class in the existing images model module, between history and save.
- Thin delegate: no request parameters built, no response handling, no transport or HTTP details, and no logic beyond delegation.
- Reach the API client through the same access path the other Image methods use.

## Implementation constraints
- The Image method is the only new route to removal; no parallel path or helper bypasses the API client.
- Do not copy the variadic forwarding of ImageCollection.remove; use explicit parameters.

## Dependencies
No new imports, packages, or configuration.

## Naming
- Method name `remove`. Parameter names exactly force and noprune, matching the low-level operation.
- Sibling model removes (volume, node, plugin) use a named force parameter with a default. Follow that convention.

## Validation
Perform no validation beyond the parameter list. The image identifier is not re-validated.

## Error handling
Do not catch, wrap, or suppress errors. API errors propagate unchanged.

## Documentation
- Docstring opens with a one-line summary of removing this image, similar to the docker rmi command.
- Args section documents force and noprune with the same meaning as the low-level operation.
- Raises section lists the API error.

## Maintainability
Keep the method flake8-clean.

## Compatibility
ImageCollection.remove, the low-level operation, and existing Image methods keep their signatures and behavior.

## Behavioral acceptance criteria
- Calling remove with no arguments makes one low-level removal call with the object's identifier, and force false and noprune false passed by keyword.
- Setting force or noprune passes that value through. A single positional true maps to force, giving force true and noprune false.
- A keyword other than force or noprune raises an argument error at the Image method, with no low-level call.
- The return value equals the low-level return value.
- A server error from the low-level operation reaches the caller unchanged.

## Test requirements
Recommended: add one unit test in the existing Image model test class, following the history, save, and tag tests. It calls remove with no arguments on a fake image and asserts the low-level call with the identifier and both options false, passed by keyword. Add no helpers.
