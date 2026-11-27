## Goals
Add `remove` to Image, delegating to the low-level removal. Change only it, its docstring, and its test; leave ImageCollection.remove unchanged.

## API contracts
- Image.remove takes optional booleans force then noprune, default false, positional or keyword.
- Always call the low-level operation: identifier positional; force and noprune by keyword, even at defaults.
- Return the result unchanged; reject unlisted arguments before any API call.

## Implementation constraints
- Place it in Image between history and save.
- Delegate thinly through the API client, like other Image methods.
- Add no logic beyond delegation, imports, or configuration; do not catch, wrap, or suppress errors; stay flake8-clean; do not copy ImageCollection.remove's variadic forwarding.

## Documentation
- Docstring starts with a one-line summary like docker rmi.
- Args: describe force and noprune as the low-level operation does. Raises: the API error.

## Behavioral acceptance criteria
- No arguments: one low-level call with force and noprune false, passed by keyword.
- Setting force or noprune passes its value through; positional true sets force only.
- Other keywords raise an argument error with no low-level call.
- Server errors from the low-level operation reach the caller unchanged.

## Test requirements
Add one Image unit test, after the tag test, for the no-argument criterion.
