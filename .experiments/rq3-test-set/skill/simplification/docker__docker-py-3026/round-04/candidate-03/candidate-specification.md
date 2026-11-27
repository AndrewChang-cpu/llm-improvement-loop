Image.remove(): remove this image.

## API contracts
- Image gains public remove taking force then noprune, both defaulting to False, positionally or by keyword, without variable-argument parameters.
- It returns the low-level result unchanged; errors propagate uncaught.

## Implementation constraints
- Call the existing low-level removal on self.client.api; build no HTTP request.
- Pass self.id positionally, then force and noprune as keywords.
- Do not copy ImageCollection.remove's variable-argument forwarding.
- Add no imports, helpers, validation, or exception handling; keep existing signatures.

## Module architecture
- Place remove in Image in docker/models/images.py, between history and save.
- Change only docker/models/images.py and tests/unit/models_images_test.py.

## Documentation
- Summary: Remove this image.
- Args: force (bool): Force removal; noprune (bool): Do not delete untagged parents.
- Raises docker.errors.APIError on server error; omit Returns and Example.

## Test requirements
- Add test_remove between test_history and test_save in ImageTest; alter no existing test.
- test_remove: call without arguments; assert remove_image gets the image id positionally and force=False, noprune=False by keyword.
