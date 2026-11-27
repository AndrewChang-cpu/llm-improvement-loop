## API contracts
- `Lambda` requires Callable `func`, stored as `func`. A non-callable `func` raises AssertionError "func must be callable".
- `Lambda` on `img` returns `func(img)` with no copy or type check.
- `Lambdad` requires `keys` (KeysCollection) and `func`, storing a `Lambda` as `lambd`.
- `Lambdad` returns a shallow copy, `self.keys` mapped through `lambd`; input unchanged.
- Missing keys raise KeyError; empty keys raise ValueError "keys unspecified" from MapTransform.
- `func` applies whole to each key, even `nn.Sequential`.

## Implementation constraints
- `Lambda` subclasses `Transform` and its `__init__` skips super.
- `Lambdad` subclasses `MapTransform`, sets `keys` before building `Lambda` so empty keys raise first, and delegates to `lambd`.
- array.py adds no imports. dictionary.py typing import becomes `Optional, Callable`; array import list gains `Lambda` after `Identity`.
- Add no dependencies. Format with Black and flake8 (line length 120, E731 enabled, tests included) without reformatting existing lines.

## Module architecture
- array.py: append `Lambda` at end of file.
- dictionary.py: add `Lambdad` after `ConcatItemsd`, then chained `LambdaD` and `LambdaDict` aliases of `Lambdad` after `ConcatItemsD`.

## Documentation
- `Lambda` docstring: summary "Apply a user-defined lambda as a transform."; example: `:emphasize-lines: 2`, (10, 2, 2) array, `func` keeping first 4 along axis 0.
- `Lambdad` docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; `:emphasize-lines: 2`; example uses `image`, `label`, `keys='label'`; See-also MapTransform.
- docs/source/transforms.rst: add `Lambda` (8-tilde underline) before `SplitChannel`, and `Lambdad` (9-tilde underline) after `ConcatItemsd`, each with `autoclass`, `:members:`, `:special-members: __call__`.

## Test requirements
- tests/test_lambda.py: `TestLambda(NumpyImageTestCase2D)`, header "Copyright 2020 MONAI Consortium".
- `test_lambda_identity`: nested `identity_func` returns input; output allclose to `identity_func(self.imt)`.
- `test_lambda_slicing`: nested `slice_func` slices axis 2 with `:6` and axis 3 with `::-2`; output allclose to `slice_func(self.imt)`.
- tests/test_lambdad.py: `TestLambdad(NumpyImageTestCase2D)`, same header; tests mirror Lambda tests with key `img`, `keys=data.keys()`, `output["img"]`.
- Add no other tests.
