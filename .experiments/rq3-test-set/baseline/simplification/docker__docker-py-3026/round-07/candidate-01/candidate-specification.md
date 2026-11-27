## Goals
Add instance method `remove` to Image, delegating to the low-level image removal operation.

## Scope
One Image method, its docstring, and one unit test. ImageCollection.remove and the low-level operation stay unchanged.

## API contracts
- Public instance method `remove` on Image; parameters force, then noprune, each an optional boolean defaulting to false, passable positionally or by keyword.
- Delegate with the identifier positional and force and noprune keyword, even at defaults.
- Return the low-level result unchanged.
- Reject arguments outside the parameter list before any API call.

## Module architecture
- Place between history and save as a thin API-client delegate, like other Image methods: no request building or response handling.

## Implementation constraints
- Image.remove is the only removal route; add no bypass.
- Do not copy ImageCollection.remove's variadic forwarding; no logic beyond delegation.

## Dependencies
No new imports, packages, or configuration.

## Error handling
Do not catch, wrap, suppress, or validate beyond the parameter list.

## Documentation
- Docstring opens with a one-line summary, like docker rmi.
- Args documents force and noprune as the low-level operation does; Raises lists the API error.

## Maintainability
Keep the method flake8-clean.

## Behavioral acceptance criteria
- No arguments: one low-level call with the identifier and force and noprune false, passed by keyword.
- Setting force or noprune passes its value through; a single positional true sets force only.
- A keyword other than force or noprune raises an argument error without a low-level call.
- A server error reaches the caller unchanged.

## Test requirements
Add one unit test after the history, save, and tag tests, asserting the no-argument criterion.
