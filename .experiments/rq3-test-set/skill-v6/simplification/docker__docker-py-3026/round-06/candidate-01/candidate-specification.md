Image.remove: remove this image

## API contracts
- Instance method; `force` and `noprune` booleans default `False`.
- Call `self.client.api.remove_image` passing `self.id` positionally and `force`, `noprune` as keywords; no `*args` or `**kwargs`.
- Return the result; propagate `docker.errors.APIError`.
- Docstring: summary `Remove this image.`; Args `force (bool): Force removal`, `noprune (bool): Do not delete untagged parents`; no Returns; Raises `:py:class:`docker.errors.APIError``, indented `If the server returns an error.`
- Flake8 clean, 79 columns; one argument per line, trailing comma.

## Scope
- Change only `docker/models/images.py` and `tests/unit/models_images_test.py`; add the method after `history`.

## Test requirements
- Add `test_remove` to `ImageTest` between `test_history` and `test_save`.
- Call `image.remove()` on `client.images.get(FAKE_IMAGE_ID)`; assert `remove_image` received `FAKE_IMAGE_ID`, `force=False`, `noprune=False`.
