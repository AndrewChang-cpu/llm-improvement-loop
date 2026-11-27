Image.remove(): remove this image via the low-level API client.

## API contracts
- Image gains public method remove taking force, then noprune, both defaulting to False and passable positionally or by keyword.
- Return the low-level result unchanged. Errors propagate; catch nothing.
- A no-argument call must reach the low-level removal with the image id, force=False, and noprune=False.

## Implementation constraints
- Call the existing low-level image removal method on self.client.api; build no HTTP request.
- Pass self.id positionally, then force and noprune as keyword arguments.
- Do not copy the variable-argument forwarding of ImageCollection.remove.
- Add no imports, helpers, validation, or exception handling; change no existing code.

## Module architecture
- Place the method in class Image in docker/models/images.py between history and save.
- Change only docker/models/images.py and tests/unit/models_images_test.py.

## Documentation
- Docstring summary: Remove this image.
- Args: force (bool): Force removal of the image; noprune (bool): Do not delete untagged parents.
- Raises docker.errors.APIError: On server error.

## Test requirements
- Add test_remove in the Image test class between test_history and test_save.
- test_remove: call remove with no arguments on the fake image; assert remove_image received the image id positionally and force=False and noprune=False as keywords.
- Change no existing test.
