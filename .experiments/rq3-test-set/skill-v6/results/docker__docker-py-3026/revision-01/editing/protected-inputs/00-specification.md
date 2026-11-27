Image.remove: remove this image through the client API

## API contracts
- `Image.remove`: instance method on `Image`; parameters `force`, then `noprune`, in that order.
- Both parameters: boolean, default `False`, accepted positionally or by keyword; no other parameters.
- No `*args` and no `**kwargs` on this method.
- Call `remove_image` on `self.client.api` with `self.id` as the first positional argument, then `force` and `noprune` passed as keyword arguments named `force` and `noprune`, on every call.
- Return the value `remove_image` returns, unchanged.
- `docker.errors.APIError` from `remove_image` propagates; catch nothing.

## Implementation constraints
- Delegate only through `self.client.api`, as `history`, `save`, and `tag` do; build no URLs or request parameters in the model.
- Leave `ImageCollection.remove` and `APIClient.remove_image` unchanged; `ImageCollection.remove`'s `*args`/`**kwargs` signature is not a precedent for this method.
- Add no imports.
- flake8 clean at default line length 79; end the multi-line call with a trailing comma.

## Module architecture
- Change only `docker/models/images.py` and `tests/unit/models_images_test.py`.
- In `docker/models/images.py`, add the method to class `Image`, directly after `history`.

## Documentation
- Summary line: `Remove this image.`
- Args: `force (bool): Force removal of the image`; `noprune (bool): Do not delete untagged parents`.
- Raises: `:py:class:`docker.errors.APIError``, then indented `If the server returns an error.`
- No Returns section.

## Test requirements
- Add `test_remove` to class `ImageTest` in `tests/unit/models_images_test.py`, after `test_history`, before `test_save`.
- `ImageCollectionTest.test_remove` already exists; do not change it.
- Test: call `image.remove()` with no arguments; assert `client.api.remove_image` called with `FAKE_IMAGE_ID`, `force=False`, `noprune=False`.
- Do not modify existing tests.
