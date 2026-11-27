Image.remove(): remove this image.

## API contracts
- Image gains public method remove taking force then noprune, both defaulting to False, passable positionally or by keyword, with no variable-argument parameters or forwarding.
- It returns the low-level result unchanged; errors propagate.
- A no-argument call passes the image id, force False, and noprune False to the low-level removal.

## Implementation constraints
- Call self.client.api's existing remove_image; build no HTTP request.
- Pass self.id positionally, then force and noprune as keywords.
- Add no imports, helpers, validation, or exception handling; change no existing signature.

## Module architecture
- Place remove in class Image, between history and save.
- Change only docker/models/images.py and tests/unit/models_images_test.py.

## Documentation
- Docstring summary: Remove this image.
- Args: force (bool): Force removal; noprune (bool): Do not delete untagged parents.
- Raises docker.errors.APIError on server error.

## Test requirements
- Add test_remove between test_history and test_save; change no existing test.
- test_remove: call remove with no arguments; assert remove_image received the image id positionally and force=False, noprune=False as keywords.
