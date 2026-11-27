Image.remove(): remove this image through the low-level API client.

## API contracts
- Image gains a public method remove with two named parameters, force then noprune, after self. Both default to False and may be passed positionally or by keyword.
- remove takes no variable positional or variable keyword parameters.
- remove returns the low-level removal result unchanged.
- Low-level errors propagate unchanged; remove catches nothing.
- A call with no arguments reaches the low-level removal with the image id, force False, and noprune False.

## Implementation constraints
- Call the existing low-level removal through self.client.api; build no request or HTTP call.
- Pass self.id positionally, then force and noprune as keyword arguments.
- Do not copy the variable-argument forwarding used by ImageCollection.remove.
- Add no imports, helpers, validation, or exception handling.
- Change no existing method or API signature.

## Module architecture
- Place remove in class Image in docker/models/images.py between history and save, keeping alphabetical order: history, remove, save, tag.
- Changed files: docker/models/images.py and tests/unit/models_images_test.py only.

## Documentation
- Docstring summary is exactly: Remove this image.
- Args section: force (bool): Force removal of the image, and noprune (bool): Do not delete untagged parents.
- Raises section naming docker.errors.APIError with the text: If the server returns an error.
- No Returns or Example section.

## Test requirements
- Add test_remove to the Image test class after test_history and before test_save.
- test_remove: get the fake image from the fake client, call remove with no arguments, and assert the fake remove_image was called with the image id positionally and force=False and noprune=False as keywords.
- The fake API is unspecced, so match the call shape exactly.
- Change no existing test.
