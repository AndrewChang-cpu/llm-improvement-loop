## Goals
Add instance method `remove` to Image, delegating to the low-level image removal call. Change only it, its docstring, and its test; leave ImageCollection.remove unchanged.

## API contracts
Public instance method `remove` on Image: optional booleans force, then noprune, each defaulting to false, positional or keyword.
Always call the low-level operation with the identifier positionally and force and noprune by keyword, even at defaults.
Return its result unchanged. Reject arguments outside the parameter list before any API call.

## Implementation constraints
Place the method in the Image class between history and save.
Delegate thinly through the API client like other Image methods: no request building, response handling, or transport.
Do not copy the variadic forwarding of ImageCollection.remove.
Add no logic beyond delegation, no imports, packages, or configuration.
Do not catch, wrap, or suppress errors, or validate beyond the parameter list; stay flake8-clean.

## Documentation
Docstring opens with a one-line summary, like the docker rmi command. Args describe force and noprune as the low-level operation does. Raises lists the API error.

## Behavioral acceptance criteria
No arguments: one low-level call with the identifier, force and noprune false, passed by keyword.
Setting force or noprune passes its value through; a positional true sets force only.
Any other keyword raises an argument error with no low-level call.
A server error from the low-level operation reaches the caller unchanged.

## Test requirements
Add one Image unit test after the history, save, and tag tests, asserting the no-argument criterion.
