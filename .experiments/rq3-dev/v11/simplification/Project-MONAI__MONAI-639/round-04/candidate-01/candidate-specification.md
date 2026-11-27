Lambda and Lambdad transforms

## API contracts
- `Lambda` takes required `func` (Callable), stored as attribute `func`. A non-callable `func` raises AssertionError "func must be callable".
- Calling `Lambda` on `img` returns `func(img)` with no copy or type check.
- `Lambdad` takes required `keys` (KeysCollection) and `func`, and stores one `Lambda` built from `func` as `lambd`.
- Calling `Lambdad` on `data` returns a shallow copy mapping each key in `self.keys` through `lambd`; input is unchanged.
- Missing keys raise KeyError; empty keys raise ValueError "keys unspecified" before the func assertion.
- `func` applies whole to each key, even callable iterables like torch `nn.Sequential`.

## Implementation constraints
- `Lambda` subclasses `Transform`; its `__init__` does not call super.
- `Lambdad` subclasses `MapTransform`, initializes it with `keys` first, and delegates per-item work to `lambd`.
- Never assign a lambda to a name.
- array.py: add no imports. dictionary.py: typing import becomes `Optional, Callable`; add `Lambda` to the array import list after `Identity`.
- Add no dependencies. Format with Black and flake8 (line length 120, E731 enabled, tests/ checked); reformat no existing lines.

## Module architecture
- array.py: append `Lambda` at end.
- dictionary.py: add `Lambdad` after `ConcatItemsd`, then `LambdaD` and `LambdaDict` bound to `Lambdad` after `ConcatItemsD`, chained.

## Documentation
- `Lambda` docstring: summary "Apply a user-defined lambda as a transform."; `:emphasize-lines: 2` example: (10, 2, 2) array, `func` keeping the first 4 along axis 0.
- `Lambdad` docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; `:emphasize-lines: 2` example with `image` and `label`, `keys='label'`; See-also MapTransform.
- docs/source/transforms.rst: add `Lambda` before `SplitChannel` (8-tilde underline) and `Lambdad` after `ConcatItemsd` (9-tilde underline), each with `autoclass`, `:members:`, `:special-members: __call__`.

## Test requirements
- tests/test_lambda.py: `TestLambda(NumpyImageTestCase2D)`, header "Copyright 2020 MONAI Consortium".
- `test_lambda_identity`: nested `identity_func` returns input; output allclose to `identity_func(self.imt)`.
- `test_lambda_slicing`: nested `slice_func` slices axis 2 with `:6` and axis 3 with `::-2`; output allclose to `slice_func(self.imt)`.
- tests/test_lambdad.py: `TestLambdad(NumpyImageTestCase2D)`, same header; tests mirror Lambda tests with key `img`, `keys=data.keys()`, `output["img"]`.
- No other tests.
