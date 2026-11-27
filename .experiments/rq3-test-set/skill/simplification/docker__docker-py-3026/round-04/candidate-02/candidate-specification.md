Image.remove(): remove this image via the low-level API client.

## API contracts
- Public method Image.remove takes force and noprune (both default False), positionally or by keyword, with no variable-argument parameters.
- Returns the low-level result unchanged; errors propagate.

## Implementation constraints
- Call self.client.api.remove_image; build no HTTP request.
- Pass self.id positionally, then force and noprune as keywords.
- Do not copy ImageCollection.remove's variable-argument forwarding.
- Add no imports, helpers, validation, or error handling; change no existing signature.

## Module architecture
- Place remove in class Image in docker/models/images.py, between history and save.
- Change only docker/models/images.py and tests/unit/models_images_test.py.

## Documentation
- Docstring summary: Remove this image.
- Args: force (bool): Force removal; noprune (bool): Do not delete untagged parents.
- Raises docker.errors.APIError on server error; no Returns or Example section.

## Test requirements
- Add test_remove between test_history and test_save in the Image test class; change no other test.
- test_remove: call remove with no arguments; assert remove_image received the image id positionally and force=False, noprune=False as keywords.
