Image.remove(): remove this image through the low-level API client.

## API contracts
- Image gains public method remove with parameters force, then noprune, both named and defaulting to False; callers may pass them positionally or by keyword.
- remove has no variable positional or keyword catch-all parameters.
- remove returns the low-level removal result unchanged. Errors propagate unchanged; remove catches nothing.
- A no-argument call must reach the low-level removal with the image id, force=False, and noprune=False.

## Implementation constraints
- Call self.client.api's existing image removal method; build no request and call no HTTP layer directly.
- Pass self.id positionally, then force and noprune as keyword arguments.
- Do not copy the variable-argument forwarding used by ImageCollection.remove.
- Add no imports, helpers, validation, or exception handling. Change no existing method or low-level API signature.

## Module architecture
- Place the method in class Image in docker/models/images.py between history and save, keeping alphabetical order: history, remove, save, tag.
- Changed files: docker/models/images.py and tests/unit/models_images_test.py only.

## Documentation
- Docstring summary line is exactly: Remove this image.
- Args section: force (bool): Force removal of the image, and noprune (bool): Do not delete untagged parents.
- Raises section naming docker.errors.APIError with the text: If the server returns an error.
- No Returns or Example section.

## Test requirements
- Add test_remove to the Image test class after test_history and before test_save.
- test_remove: get the fake image from the fake client, call remove with no arguments, and assert the fake remove_image was called with the image id positionally and force=False and noprune=False as keywords.
- The fake API is an unspecced mock, so the call shape must match exactly.
- Change no existing test.
