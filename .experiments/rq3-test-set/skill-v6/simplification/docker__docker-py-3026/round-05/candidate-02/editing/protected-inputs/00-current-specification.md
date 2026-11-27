Image.remove: remove this image

## API contracts
- Instance method; booleans `force` then `noprune`, default `False`.
- Call `self.client.api.remove_image` with `self.id` positionally and `force`, `noprune` by keyword; no `*args` or `**kwargs`.
- Return the result; propagate `docker.errors.APIError`.

## Implementation constraints
- Delegate only through `self.client.api`. Keep flake8 clean at line length 79; end the multi-line call with `noprune=noprune,`.

## Module architecture
- Change only `docker/models/images.py` and `tests/unit/models_images_test.py`; add the method after `history`.

## Documentation
- Summary `Remove this image.`; no Returns section.
- Args: `force (bool): Force removal`; `noprune (bool): Do not delete untagged parents`.
- Raises `:py:class:`docker.errors.APIError``; indented `If the server returns an error.`

## Test requirements
- Add `test_remove` to `ImageTest` between `test_history` and `test_save`; change no other tests.
- Call `image.remove()` on `client.images.get(FAKE_IMAGE_ID)`; assert `client.api.remove_image` received `FAKE_IMAGE_ID`, `force=False`, `noprune=False`, one argument per line, trailing comma after `noprune=False`.
