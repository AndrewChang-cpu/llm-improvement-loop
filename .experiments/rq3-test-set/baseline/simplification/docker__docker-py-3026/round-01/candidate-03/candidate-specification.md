## Goals

- Add an instance method `remove` to the Image model that deletes the image the object represents from the Docker host by delegating to the low-level image removal operation of the API client.
- Expose its force and noprune options on the model method so callers need not use the API client directly.

## Scope

In scope: one new Image instance method, its docstring, and one unit test. Out of scope: changes to ImageCollection.remove, the low-level operation, other models, Image listing or lookup, and documentation pages. The draft's reference to an earlier pull request is provenance only.

## Workflows

1. A caller obtains an Image object, for example from the images collection.
2. The caller invokes remove, optionally setting force and/or noprune.
3. The method calls the low-level removal operation with the image identifier and both options, passed by keyword.
4. The method returns that operation's return value unchanged.
5. Server errors from the low-level operation propagate to the caller as API errors, with no retry or suppression.

## API contracts

- The only new public name is `remove`, an instance method on Image.
- Its two named parameters, in order, are force and noprune. Each is optional, boolean, and defaults to false. It takes no variadic positional or keyword parameters.
- Callers may pass them positionally (force first) or by keyword.
- The call into the API client passes the image identifier positionally and passes force and noprune by keyword, even when they hold default values.
- The return value is passed through without transformation.
- Any other argument is rejected by the parameter list with an argument error at the Image method boundary, before any API call.

## Module architecture

- Place the method inside the Image class in the existing images model module, between the history and save methods, keeping alphabetical order (history, remove, save, tag).
- The method is a thin delegate: it builds no request parameters, handles no response, and touches no transport or HTTP details.
- Reach the API client through the same access path the other Image methods use.

## Implementation constraints

- This method is the only new route to removal. Do not add a parallel path or a helper that bypasses the API client.
- Do not copy the variadic forwarding pattern of ImageCollection.remove. Use the explicit-parameter style in Naming.
- Keep the method short, with no logic beyond delegation.

## Dependencies

- No new imports, packages, or configuration.

## Naming

- The method name is `remove`. Parameter names are exactly force and noprune, matching the low-level operation.
- Sibling model removes (volume, node, plugin) declare a named force parameter with a default. Follow that explicit convention, not a variadic one.

## Validation

- The method adds no validation beyond what its parameter list enforces. The image identifier is not re-validated.

## Error handling

- Do not catch, wrap, or suppress errors. API errors propagate unchanged.
- Unknown or extra arguments raise an argument error at the method boundary, not inside the API client.

## Documentation

- The docstring opens with a one-line summary of removing this image, with a reference similar to the docker rmi command.
- The Args section documents force and noprune with the same meaning as in the low-level operation.
- The Raises section lists the API error the method can raise. A Returns section is optional.
- No documentation page changes are needed.

## Maintainability

- Keep the method flake8-clean, as the draft requires.

## Compatibility

- ImageCollection.remove, the low-level removal operation, and existing Image methods keep their signatures and behavior.

## Behavioral acceptance criteria

- Calling remove with no arguments makes one low-level removal call using the object's identifier, with force false and noprune false passed by keyword.
- Setting force or noprune passes that value through to the low-level call.
- One positional argument maps to force. For example, one positional true argument removes with force true and noprune false.
- A keyword argument other than force or noprune raises an argument error and makes no low-level call.
- The return value equals the low-level operation's return value.
- A server error from the low-level operation reaches the caller unchanged.

## Test requirements

- Recommended: add one unit test in the existing Image model test class, following the pattern of the history, save, and tag tests. It calls remove with no arguments on a fake image and asserts one low-level removal with the image identifier and force and noprune both false, passed by keyword.
- Use the existing unit test infrastructure. Add no new helpers.
