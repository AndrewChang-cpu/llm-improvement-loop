## Goals
- Add an instance method `remove` to the Image model that deletes the image the object represents from the Docker host by delegating to the low-level image removal operation on the API client.
- Expose its force and noprune options on the model method so callers need not use the API client.

## Scope
In scope: one new Image instance method, its docstring, and one unit test. Out of scope: changes to ImageCollection.remove, the low-level operation, other models, and Image listing or lookup. No documentation page changes. The draft's earlier pull request reference is provenance only.

## Workflows
1. A caller obtains an Image object, for example from the images collection get or list calls.
2. The caller invokes remove, optionally setting force and/or noprune.
3. The method calls the low-level removal operation with the image identifier and both options, passed by keyword.
4. The low-level return value is returned unchanged.
5. API errors propagate to the caller. No retry or suppression.

## API contracts
- New public name: `remove`, an instance method on Image. No other public names are added.
- Parameters, in order: force, then noprune. Each is optional, boolean, and defaults to false. No variadic positional or keyword catch-all parameters.
- Callers may pass them positionally (force first) or by keyword.
- The API client call passes the image identifier positionally and force and noprune by keyword, always, even at default values.
- Return value: whatever the low-level operation returns, unchanged.
- Any other argument is rejected by the parameter list with an argument error at the Image method boundary, before any API call.

## Module architecture
- Place the method inside the Image class in the existing images model module, between history and save, keeping alphabetical order (history, remove, save, tag).
- Thin delegate: no request parameters built, no response handling, no transport or HTTP details.
- Reach the API client through the same access path the other Image methods use.

## Implementation constraints
- The Image method is the only new route to removal. No parallel path or helper bypassing the API client.
- Do not copy the variadic forwarding of ImageCollection.remove. Use the explicit-parameter style under Naming.
- Keep the method short; no logic beyond delegation.

## Dependencies
No new imports, packages, or configuration. Use only the API client the model already reaches.

## Naming
- Method name: `remove`. Parameter names: exactly force and noprune, matching the low-level operation.
- Sibling model removes (volume, node, plugin) use a named force parameter with a default. Follow that convention.

## Validation
The method performs no validation beyond what its parameter list enforces. The image identifier comes from the Image object and is not re-validated.

## Error handling
Do not catch, wrap, or suppress errors. API errors propagate unchanged. Unknown arguments raise an argument error at the method boundary, not inside the API client.

## Documentation
- Docstring opens with a one-line summary of removing this image, similar to the docker rmi command.
- Args section documents force and noprune with the same meaning as the low-level operation.
- Raises section lists the API error. A Returns section is optional.
- No documentation page updates.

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
Recommended: add one unit test in the existing Image model test class, following the pattern of the history, save, and tag tests. It calls remove with no arguments on a fake image and asserts the low-level call with the identifier and force and noprune both false, passed by keyword. Use existing test infrastructure and add no helpers.
