## Goals
Add instance method `remove` to Image, delegating to the low-level removal operation. Change only the method and its test. Leave ImageCollection.remove unchanged.

## API contracts
- Instance method `remove` on Image: optional booleans force, then noprune, each defaulting to false; positional or keyword.
- Call the low-level operation with the identifier positionally and force and noprune by keyword, even at defaults.
- Return its result unchanged. Reject unknown arguments before any API call.

## Implementation constraints
- Place the method between history and save.
- Delegate thinly through the API client, as other Image methods do, without request building or response handling.
- Do not copy the variadic forwarding of ImageCollection.remove.
- No logic beyond delegation, imports, packages, or configuration.
- Do not catch, wrap, or suppress errors, or validate beyond the parameter list. Stay flake8-clean.

## Documentation
- Docstring: one-line summary like the docker rmi command. Args describe force and noprune as the low-level operation does. Raises lists the API error.

## Behavioral acceptance criteria
- No arguments: one low-level call with the identifier and force and noprune false, passed by keyword.
- Force or noprune passes its value through. A positional true sets force only.
- Other keywords raise an argument error with no low-level call.
- Server errors reach the caller unchanged.

## Test requirements
Add one Image unit test after the existing tag test, asserting the no-argument criterion.
