Image.remove(): remove this image through the low-level API client.

## API contracts
- Image gains public method remove(self, force, noprune), in that order.
- force and noprune default to False and may be passed positionally or by keyword.
- remove declares no variable positional or variable keyword parameters.
- remove returns the low-level removal call's return value unchanged.
- Errors from the low-level call propagate unchanged; remove catches nothing.
- A call with no arguments must reach the low-level removal with the image id, force=False, and noprune=False.

## Implementation constraints
- Call the existing low-level removal through self.client.api; build no request and call no HTTP layer directly.
- Pass self.id positionally, then force and noprune as keyword arguments.
- Do not copy the variable-argument forwarding used by ImageCollection.remove.
- Add no imports, helpers, validation, or exception handling.
- Change no existing method or low-level API signature.

## Module architecture
- Place the method in class Image in docker/models/images.py between history and save, keeping alphabetical order: history, remove, save, tag.
- Changed files: docker/models/images.py and tests/unit/models_images_test.py only.

## Documentation
- Docstring summary line is exactly: Remove this image.
- Args section: force (bool): Force removal of the image, and noprune (bool): Do not delete untagged parents.
- Raises section: docker.errors.APIError: If the server returns an error.
- No Returns or Example section.

## Test requirements
- Add test_remove to the Image test class after test_history and before test_save; change no existing test.
- test_remove: get the fake image from the fake client, call remove with no arguments, and assert the fake remove_image received the image id positionally and force=False and noprune=False as keywords.
- The fake API is an unspecced mock, so the call shape must match exactly.
