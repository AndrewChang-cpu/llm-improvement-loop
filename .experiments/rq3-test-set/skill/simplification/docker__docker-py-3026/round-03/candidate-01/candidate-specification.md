Image.remove(): remove this image through the low-level API client.

## API contracts
- Image gains public method remove with parameters force then noprune, both defaulting to False, passable positionally or by keyword, with no variable-argument parameters.
- It returns the low-level result unchanged; errors propagate uncaught.
- A no-argument call passes the image id, force False, and noprune False to the low-level removal.

## Implementation constraints
- Call the existing low-level removal method on self.client.api; build no HTTP request.
- Pass self.id positionally, then force and noprune as keywords.
- Do not copy ImageCollection.remove's variable-argument forwarding.
- Add no imports, helpers, validation, or exception handling; change no existing signature.

## Module architecture
- Place remove in class Image in docker/models/images.py, between history and save.
- Change only docker/models/images.py and tests/unit/models_images_test.py.

## Documentation
- Docstring summary: Remove this image.
- Args: force (bool): Force removal; noprune (bool): Do not delete untagged parents.
- Raises docker.errors.APIError on server error. No Returns or Example section.

## Test requirements
- Add test_remove between test_history and test_save in the Image test class; change no existing test.
- test_remove: call remove with no arguments; assert remove_image received the image id positionally and force=False, noprune=False as keywords.
