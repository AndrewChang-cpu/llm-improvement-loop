Image.remove: remove this image through the client API

## API contracts
- `Image.remove`: instance method; parameters `force`, then `noprune`, in that order; no others, no `*args` or `**kwargs`.
- Both parameters: boolean, default `False`, positional or keyword.
- Call `remove_image` on `self.client.api` with `self.id` positionally and `force`, `noprune` as keywords, every call.
- Return its result unchanged.
- Let `docker.errors.APIError` propagate.

## Implementation constraints
- Delegate only through `self.client.api`, as `history`, `save`, and `tag` do; build no URLs or request parameters.
- Leave `ImageCollection.remove` and `APIClient.remove_image` unchanged; `ImageCollection.remove`'s `*args`/`**kwargs` is not a precedent.
- Add no imports.
- flake8 at default line length 79.
- The multi-line `remove_image` call ends with a trailing comma after `noprune=noprune`.

## Module architecture
- Change only `docker/models/images.py` and `tests/unit/models_images_test.py`.
- Add the method to class `Image` directly after `history`.

## Documentation
- Summary line: `Remove this image.`; no Returns section.
- Args: `force (bool): Force removal of the image`; `noprune (bool): Do not delete untagged parents`.
- Raises: `:py:class:`docker.errors.APIError``, then indented `If the server returns an error.`

## Test requirements
- Add `test_remove` to class `ImageTest`, after `test_history`, before `test_save`. Leave existing tests, including `ImageCollectionTest.test_remove`, unchanged.
- `test_remove`: get the image with `client.images.get(FAKE_IMAGE_ID)`, call `image.remove()` with no arguments.
- Assert `client.api.remove_image` was called with `FAKE_IMAGE_ID`, `force=False`, `noprune=False`, written as a multi-line assert: one argument per line, a trailing comma after `noprune=False`, closing `)` on its own line.
