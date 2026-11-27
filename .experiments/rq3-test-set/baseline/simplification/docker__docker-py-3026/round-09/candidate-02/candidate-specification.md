## Goals
Add `remove` to Image, delegating to the low-level image removal. Edit only the method, docstring, and test.

## API contracts
- Image.remove takes optional booleans force, then noprune, default false, positional or keyword.
- Always call the low-level operation with the identifier positional and force and noprune by keyword, even at defaults.
- Return its result unchanged. Reject arguments outside the parameter list before any API call.

## Implementation constraints
- Place the method in Image between history and save.
- Delegate thinly through the API client, like other Image methods. Do not copy ImageCollection.remove's variadic forwarding.
- Add no logic beyond delegation. Do not catch, wrap, or suppress errors. Stay flake8-clean.

## Documentation
- Docstring opens with a one-line summary, like the docker rmi command.
- Args describe force and noprune as the low-level operation does; Raises lists the API error.

## Behavioral acceptance criteria
- No arguments: one low-level call, identifier positional, force and noprune false by keyword.
- Setting force or noprune passes its value through; a positional true sets force only.
- Any other keyword raises an argument error with no low-level call.
- A server error from the low-level operation reaches the caller unchanged.

## Test requirements
Add one Image unit test after the history, save, and tag tests, asserting the no-argument criterion.
