## API contracts
- `Lambda` takes required `func` (Callable); a non-callable `func` raises AssertionError "func must be callable".
- Calling `Lambda` on `img` returns `func(img)` with no copy or type check.
- `Lambdad` takes required `keys` (KeysCollection) and `func`, storing a `Lambda` built from `func` as `lambd`.
- Calling `Lambdad` on `data` returns a shallow copy with `self.keys` mapped through `lambd`; input unchanged.
- Missing keys raise KeyError; empty keys raise ValueError "keys unspecified".
- `func` applies whole to each key, even `nn.Sequential`.

## Implementation constraints
- `Lambda` subclasses `Transform` and its `__init__` skips super.
- `Lambdad` subclasses `MapTransform`, sets `keys` before building `Lambda` (so empty-keys error comes first), and delegates to `lambd`.
- array.py: add no imports. dictionary.py: typing import becomes `Optional, Callable`; `Lambda` joins the array import list after `Identity`.
- Add no dependencies. Pass Black and flake8 (line length 120, E731 enabled, tests/ checked) without reformatting existing lines.

## Module architecture
- array.py: append `Lambda` at end of file.
- dictionary.py: add `Lambdad` after `ConcatItemsd`, then chained `LambdaD` and `LambdaDict` aliases after `ConcatItemsD`.

## Documentation
- `Lambda` docstring: summary "Apply a user-defined lambda as a transform."; example with `:emphasize-lines: 2`, a (10, 2, 2) array, and `func` keeping the first 4 along axis 0.
- `Lambdad` docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; `:emphasize-lines: 2`; example with `image`, `label`, `keys='label'`; See-also MapTransform.
- docs/source/transforms.rst: `Lambda` (8-tilde underline) before `SplitChannel`; `Lambdad` (9-tilde underline) after `ConcatItemsd`; each with `autoclass`, `:members:`, `:special-members: __call__`.

## Test requirements
- tests/test_lambda.py: `TestLambda(NumpyImageTestCase2D)`, header "Copyright 2020 MONAI Consortium".
- `test_lambda_identity`: nested `identity_func` returns input; output allclose to `identity_func(self.imt)`.
- `test_lambda_slicing`: nested `slice_func` slices axis 2 with `:6`, axis 3 with `::-2`; output allclose to `slice_func(self.imt)`.
- tests/test_lambdad.py: `TestLambdad(NumpyImageTestCase2D)`, same header; mirror Lambda tests with key `img`, `keys=data.keys()`, `output["img"]`.
