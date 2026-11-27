Image.remove: remove this image

## API contracts
- Instance method; booleans `force` and `noprune` default `False`.
- Call `self.client.api.remove_image` with `self.id` positional and `force`, `noprune` by keyword; no `*args` or `**kwargs`.
- Return the result; propagate `docker.errors.APIError`.
- Summary `Remove this image.`; no Returns section.
- Args: `force (bool): Force removal`; `noprune (bool): Do not delete untagged parents`.
- Raises `:py:class:`docker.errors.APIError``; indented `If the server returns an error.`
- Keep flake8 clean (79 columns); one argument per line, trailing comma.
- Change only `docker/models/images.py` and `tests/unit/models_images_test.py`; add the method after `history`.

## Test requirements
- Add `test_remove` to `ImageTest` between `test_history` and `test_save`.
- Call `image.remove()` on `client.images.get(FAKE_IMAGE_ID)`; assert `remove_image` received `FAKE_IMAGE_ID`, `force=False`, `noprune=False`.
