Image.remove: remove this image

## API contracts
- Instance method `Image.remove` takes booleans `force`, then `noprune`, both defaulting to `False`.
- Call `self.client.api.remove_image` with `self.id` positional and `force`, `noprune` keyword arguments; no `*args` or `**kwargs`.
- Return the result unchanged. Let `docker.errors.APIError` propagate.

## Implementation constraints
- Delegate only through `self.client.api`, like `history`. Add no imports. Keep flake8 clean at line length 79; use a trailing comma after `noprune=noprune` in the multi-line call.

## Module architecture
- Change only `docker/models/images.py` and `tests/unit/models_images_test.py`; add to `Image` after `history`.

## Documentation
- Summary: `Remove this image.` No Returns section.
- Args: `force (bool): Force removal`; `noprune (bool): Do not delete untagged parents`.
- Raises: `:py:class:`docker.errors.APIError``, then indented `If the server returns an error.`

## Test requirements
- Add `test_remove` to `ImageTest` between `test_history` and `test_save`.
- Call `image.remove()` on `client.images.get(FAKE_IMAGE_ID)`; assert `client.api.remove_image` called with `FAKE_IMAGE_ID`, `force=False`, `noprune=False`, one argument per line, trailing comma after `noprune=False`.
