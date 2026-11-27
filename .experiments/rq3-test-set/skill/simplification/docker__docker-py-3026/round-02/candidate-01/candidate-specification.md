Image.remove(): remove this image through the low-level API client.

## API contracts
- Image gains public method remove accepting force and noprune, both defaulting to False, positionally or by keyword.
- remove has no variable positional or keyword catch-all parameters.
- remove returns the low-level removal result unchanged; errors propagate and remove catches nothing.
- A no-argument call must reach the low-level removal with the image id, force=False, and noprune=False.

## Implementation constraints
- Call the existing image removal method on self.client.api; build no HTTP request yourself.
- Pass self.id positionally, then force and noprune as keyword arguments.
- Do not copy the variable-argument forwarding used by ImageCollection.remove.
- Add no imports, helpers, validation, or exception handling; change no existing method or low-level signature.

## Module architecture
- Place the method in class Image in docker/models/images.py, between history and save.
- Changed files: docker/models/images.py and tests/unit/models_images_test.py only.

## Documentation
- Docstring summary line is exactly: Remove this image.
- Args section: force (bool): Force removal of the image, and noprune (bool): Do not delete untagged parents.
- Raises section naming docker.errors.APIError with the text: If the server returns an error.
- No Returns or Example section.

## Test requirements
- Add test_remove to the Image test class between test_history and test_save.
- test_remove: get the image from the fake client, call remove with no arguments, and assert the fake remove_image was called with the image id positionally and force=False and noprune=False as keywords.
- Because the fake API is unspecced, the call shape must match exactly.
- Change no existing test.
