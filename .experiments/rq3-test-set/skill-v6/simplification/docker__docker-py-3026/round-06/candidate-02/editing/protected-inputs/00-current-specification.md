Image.remove: remove this image

## API contracts
- Instance method; booleans `force` and `noprune` default `False`.
- Call `self.client.api.remove_image` with `self.id` positionally and `force`, `noprune` by keyword; no `*args` or `**kwargs`.
- Return the result; propagate `docker.errors.APIError`.
- Keep flake8 clean (line length 79); one argument per line with a trailing comma.
- Change only `docker/models/images.py` and `tests/unit/models_images_test.py`; add the method after `history`.
- Summary `Remove this image.`; no Returns section.
- Args: `force (bool): Force removal`; `noprune (bool): Do not delete untagged parents`.
- Raises `:py:class:`docker.errors.APIError``; indented `If the server returns an error.`

## Test requirements
- Add `test_remove` to `ImageTest` between `test_history` and `test_save`; change nothing else.
- Call `image.remove()` on `client.images.get(FAKE_IMAGE_ID)`; assert `remove_image` received `FAKE_IMAGE_ID`, `force=False`, `noprune=False`.
