## Scope
Add an instance method `remove` to Image that delegates to the low-level image removal operation on the API client, plus its docstring and one unit test. Out of scope: ImageCollection.remove, the low-level operation, other models, image listing or lookup, and documentation pages.

## Workflows
Caller invokes `remove` on an Image; it calls the low-level removal operation with the identifier and both options by keyword.

## API contracts
- Public instance method `remove` on Image.
- Parameters in order: `force`, then `noprune`; each optional boolean defaults to false and accepts positional or keyword passing.
- The API call always passes the image identifier positionally and `force` and `noprune` by keyword, even at defaults.
- Return the low-level result unchanged.
- Unexpected arguments are rejected by the parameter list before any API call.

## Module architecture
- Place the method in the Image class of the images model module, between `history` and `save`.
- Thin delegate: no request building, response handling, or transport details.
- Reach the API client the same way other Image methods do.

## Implementation constraints
- Image.remove is the only removal route; add no bypassing path.
- Do not copy the variadic forwarding of ImageCollection.remove.
- No logic beyond delegation.

## Dependencies
No new imports, packages, or configuration.

## Naming
Method `remove`; parameters `force` and `noprune`, as in the low-level operation.

## Error handling
Do not catch, wrap, or suppress errors or add validation beyond the parameter list; API errors propagate unchanged.

## Documentation
- Docstring opens with a one-line summary similar to the `docker rmi` command.
- Args documents `force` and `noprune` as the low-level operation does.
- Raises lists the API error; Returns is optional.

## Maintainability
Keep the method flake8-clean.

## Compatibility
ImageCollection.remove, the low-level operation, and existing Image methods keep their signatures and behavior.

## Behavioral acceptance criteria
- No arguments: one low-level call with the identifier, and `force` and `noprune` both false, passed by keyword.
- Setting `force` or `noprune` passes its value through; a single positional `true` sets `force` only.
- An unknown keyword raises an argument error with no low-level call.
- A server error reaches the caller unchanged.

## Test requirements
Add one unit test in the existing Image test class, following the history, save, and tag tests, asserting the no-argument criterion. Use existing helpers.
