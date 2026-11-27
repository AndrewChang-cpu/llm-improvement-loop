## API contracts
- Image.remove takes optional booleans force and noprune, default false, positional or keyword.
- Always call the low-level operation: identifier positional; force and noprune by keyword, even at defaults.
- Return the result unchanged; reject unlisted arguments before any API call.

## Implementation constraints
- Add `remove` to Image between history and save, changing only it, its docstring, and its test.
- Delegate thinly through the API client. Add no logic beyond delegation, imports, or configuration. Do not catch, wrap, or suppress errors. Stay flake8-clean. Do not copy ImageCollection.remove's variadic forwarding.

## Documentation
- Docstring starts with a one-line summary like docker rmi.
- Args: force and noprune as in the low-level operation. Raises: the API error.

## Behavioral acceptance criteria
- No arguments: one keyword-passed low-level call with force and noprune false.
- Setting force or noprune passes its value; positional true sets force only.
- Other keywords raise an argument error with no low-level call.
- Server errors reach the caller unchanged.

## Test requirements
Add one Image unit test, after the tag test, for the no-argument criterion.
