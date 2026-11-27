Image.remove(): remove this image through the low-level API.

## API contracts
- Public method remove takes force then noprune, both defaulting to False and passable positionally or by keyword; it has no variable-argument parameters.
- remove returns the low-level result unchanged. Errors propagate; remove catches nothing.
- A no-argument call passes the image id, force=False, and noprune=False to the low-level removal.

## Implementation constraints
- Call the existing low-level removal method on self.client.api; build no HTTP request.
- Pass self.id positionally, then force and noprune as keyword arguments.
- Do not copy ImageCollection.remove's variable-argument forwarding.
- Add no imports, helpers, validation, or exception handling. Change no existing method or low-level API signature.

## Module architecture
- Place the method in class Image in docker/models/images.py between history and save.
- Change only docker/models/images.py and tests/unit/models_images_test.py.

## Documentation
- Docstring summary: Remove this image.
- Args: force (bool): Force removal of the image; noprune (bool): Do not delete untagged parents.
- Raises docker.errors.APIError: If the server returns an error.
- No Returns or Example section.

## Test requirements
- Add test_remove to the Image test class after test_history and before test_save.
- test_remove: call remove with no arguments; assert remove_image received the image id positionally and force=False and noprune=False by keyword.
- Change no existing test.
