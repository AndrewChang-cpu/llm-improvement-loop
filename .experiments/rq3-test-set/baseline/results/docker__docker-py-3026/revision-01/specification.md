## Goals

- Give the Image model an instance method named `remove` that deletes the image the object represents from the Docker host. The method delegates to the existing low-level image removal operation on the API client.
- Expose the two removal options of that operation (force and noprune) on the model method, so model callers do not need to drop to the API client.

## Scope

In scope: one new instance method on the Image model class, its docstring, and a unit test for it.

Out of scope: any change to ImageCollection.remove, to the low-level removal operation, to other Model classes, or to the Image listing and lookup behavior. No documentation page change is required.

The draft's reference to an earlier pull request is provenance only and is not a requirement.

## Workflows

1. A caller obtains an Image object, for example from a get or list call on the images collection.
2. The caller invokes remove on that object, optionally setting force and/or noprune.
3. The method calls the low-level removal operation with the image's identifier and both options, passing the options by keyword.
4. The value returned by the low-level operation is returned to the caller unchanged.
5. A server error raised by the low-level operation propagates to the caller as an API error. The method adds no retry and no error swallowing.

## API contracts

- The new public name is `remove`, an instance method on Image. No other public names are added.
- The method has two named parameters, in this order: force and noprune. Each is optional, boolean, and defaults to false. The method takes no variadic positional or keyword catch-all parameters.
- Callers may pass force and noprune positionally (force first, then noprune) or by keyword.
- The call into the API client passes the image identifier as the first positional argument, and passes force and noprune explicitly by keyword. Both are passed even when they hold their default values.
- The return value is whatever the low-level removal operation returns, passed through without transformation.
- Any argument that is not one of the two named parameters is rejected by the method's own parameter list, with an argument error raised at the Image method boundary, before any API call is made.

## Module architecture

- The method lives inside the Image class in the existing images model module.
- Position it between the existing history method and the existing save method, keeping the class's alphabetical method order (history, remove, save, tag).
- The method is a thin delegate. It builds no request parameters, handles no response, and does not touch transport or HTTP details.
- Reach the API client through the same access path the other Image methods use.

## Implementation constraints

- The Image method is the only new route to removal. Do not add a parallel path or a helper that bypasses the API client.
- Do not copy the variadic forwarding pattern of ImageCollection.remove. The Image method follows the explicit-parameter style described under Naming.
- Keep the method short. Do not add logic beyond the delegation.

## Dependencies

- No new imports, packages, or configuration. The method uses only the API client that the model already reaches.

## Naming

- The method name is `remove`.
- The parameter names are exactly force and noprune, matching the names of the low-level operation's parameters.
- Model-level removes on sibling classes (volume, node, plugin) declare a named force parameter with a default. Follow that explicit-parameter convention rather than a variadic one.

## Validation

- The method performs no validation of its own beyond what its parameter list enforces.
- The image identifier comes from the Image object and is not re-validated by the model method.

## Error handling

- Do not catch, wrap, or suppress errors. API errors from the low-level operation propagate unchanged.
- Unknown or extra arguments raise an argument error at the method boundary, not later inside the API client.

## Documentation

- The docstring opens with a one-line summary of removing this image, with a similar-to reference to the docker rmi command.
- The Args section documents force and noprune with the same meaning as the low-level operation.
- The Raises section lists the API error the method can raise.
- A Returns section is optional.
- Documentation pages need no update.

## Maintainability

- Keep the method flake8-clean, as the draft requires.

## Compatibility

- The signatures and behavior of ImageCollection.remove, the low-level removal operation, and the existing Image methods are unchanged.

## Behavioral acceptance criteria

- Calling remove on an Image object with no arguments results in one low-level removal call that uses the object's identifier, with force false and noprune false passed by keyword.
- Calling remove with force set results in force being passed through with that value. noprune behaves the same way.
- A single positional argument maps to force. For example, a call with one positional true argument removes with force true and noprune false.
- Passing a keyword argument other than force or noprune raises an argument error at the Image method, and no low-level call is made.
- The return value of remove equals the return value of the low-level removal operation.
- A server error raised by the low-level removal operation reaches the caller unchanged.

## Test requirements

- Recommended: add one unit test for remove in the existing Image model test class. Follow the pattern of the other per-method Image tests (history, save, tag). The test calls remove with no arguments on a fake image and asserts that the low-level removal was called with the image identifier and with force and noprune both false, passed by keyword.
- Use the existing unit test infrastructure. Add no new test helpers.
