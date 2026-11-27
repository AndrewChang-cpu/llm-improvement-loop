## Goals
Add `remove` to Image, delegating to the low-level removal. Change only it, its docstring, and its test.

## API contracts
- Image.remove takes optional booleans force then noprune, default false, positional or keyword.
- Call the low-level operation with the identifier positional and force and noprune by keyword, even at defaults.
- Return its result unchanged.

## Implementation constraints
- Place the method in Image between history and save.
- Delegate thinly through the API client, adding no request or response handling.
- Do not copy ImageCollection.remove's variadic forwarding.
- Add no other logic. Stay flake8-clean.

## Documentation
- Docstring opens with a one-line summary like the docker rmi command.
- Args document force and noprune as the low-level operation does; Raises lists API errors.

## Behavioral acceptance criteria
- No arguments: one low-level call with the identifier and force and noprune both false.
- Force and noprune pass their values through; a positional true sets force only.
- Any other keyword raises an argument error before any API call.
- A low-level server error reaches the caller unchanged.

## Test requirements
Add one Image unit test after the history, save, and tag tests, asserting the no-argument criterion.
