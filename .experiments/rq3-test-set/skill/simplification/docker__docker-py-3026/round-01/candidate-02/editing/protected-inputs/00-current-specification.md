Image.remove(): remove this image through the low-level API client.

## API contracts
- Image gains a public method named remove with two parameters after self, in this order: force, then noprune.
- force and noprune are named parameters defaulting to False; callers may pass them positionally or by keyword.
- remove declares no variable positional or variable keyword catch-all parameters.
- remove returns the value returned by the low-level image removal call, unchanged.
- Errors raised by the low-level call propagate unchanged; remove catches nothing.
- A call with no arguments must reach the low-level removal with the image id, force=False, and noprune=False.

## Implementation constraints
- Call the existing low-level removal through self.client.api; build no request and call no HTTP layer directly.
- Pass self.id as the first positional argument, then force and noprune as keyword arguments.
- Do not copy the variable-argument forwarding used by ImageCollection.remove.
- Add no imports, helpers, validation, or exception handling.
- Change no existing method, and no low-level API signature.

## Module architecture
- Add the method inside class Image in docker/models/images.py, between history and save.
- Keep Image methods alphabetical: history, remove, save, tag.
- Changed files: docker/models/images.py and tests/unit/models_images_test.py only.

## Documentation
- Docstring summary line is exactly: Remove this image.
- Docstring has an Args section with force (bool): Force removal of the image, and noprune (bool): Do not delete untagged parents.
- Docstring has a Raises section naming docker.errors.APIError with the text: If the server returns an error.
- Docstring has no Returns or Example section.

## Test requirements
- Add test_remove to the Image test class in tests/unit/models_images_test.py, after test_history and before test_save.
- test_remove: get the fake image from the fake client, call remove with no arguments, and assert the fake remove_image was called with the fake image id positionally and force=False and noprune=False as keywords.
- The fake API is an unspecced mock, so the call shape must match exactly.
- Change no existing test.
