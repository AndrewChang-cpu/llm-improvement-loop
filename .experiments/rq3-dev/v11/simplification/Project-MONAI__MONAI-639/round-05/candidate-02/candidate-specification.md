## API contracts
- `Lambda` requires callable `func`, stored as attribute `func`; a non-callable raises AssertionError "func must be callable".
- Calling `Lambda` on `img` returns `func(img)` without copying or type checks.
- `Lambdad` requires `keys` (KeysCollection) and `func`, storing a `Lambda` built from `func` as `lambd`.
- Calling `Lambdad` on `data` returns a shallow copy with `self.keys` mapped through `lambd`; input unchanged.
- Missing keys raise KeyError; empty keys raise ValueError "keys unspecified".
- `func` applies whole to each key, even callable iterables like `nn.Sequential`.

## Implementation constraints
- `Lambda` subclasses `Transform` without calling super in `__init__`.
- `Lambdad` subclasses `MapTransform`, sets `keys` before building `Lambda` so empty keys fail first, and delegates per-item work to `lambd`.
- Add no dependencies; format with Black and flake8 (line length 120, E731 and tests/ checked); reformat no existing lines.
- array.py: no new imports. dictionary.py: typing import becomes `Optional, Callable`; import `Lambda` from array after `Identity`.

## Module architecture
- array.py: append `Lambda` at end of file.
- dictionary.py: add `Lambdad` after `ConcatItemsd`, then chained aliases `LambdaD` and `LambdaDict` after `ConcatItemsD`.

## Documentation
- `Lambda` docstring: summary "Apply a user-defined lambda as a transform."; example: `:emphasize-lines: 2`, (10, 2, 2) array, `func` keeps first 4 along axis 0.
- `Lambdad` docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; `:emphasize-lines: 2`; example uses `image`, `label`, `keys='label'`; See-also MapTransform.
- docs/source/transforms.rst: add `Lambda` (8-tilde underline) before `SplitChannel`, `Lambdad` (9-tilde) after `ConcatItemsd`, each with `autoclass`, `:members:`, `:special-members: __call__`.

## Test requirements
- tests/test_lambda.py: `TestLambda(NumpyImageTestCase2D)`, header "Copyright 2020 MONAI Consortium".
- `test_lambda_identity`: nested `identity_func` returns input; output allclose to `identity_func(self.imt)`.
- `test_lambda_slicing`: nested `slice_func` slices axis 2 with `:6` and axis 3 with `::-2`; output allclose to `slice_func(self.imt)`.
- tests/test_lambdad.py: `TestLambdad(NumpyImageTestCase2D)`, same header; mirror Lambda tests with key `img`, `keys=data.keys()`, `output["img"]`.
- Add no other tests.
