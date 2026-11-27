## API contracts
- `Lambda` takes required `func` (Callable), stored as attribute `func`. A non-callable `func` raises AssertionError "func must be callable".
- Calling `Lambda` on `img` returns `func(img)` with no copy or type check.
- `Lambdad` takes required `keys` (KeysCollection) and `func`, storing a `Lambda` built from it as `lambd`.
- Calling `Lambdad` on `data` returns a shallow copy with `self.keys` mapped through `lambd`; input unchanged.
- Missing keys raise KeyError; empty keys raise ValueError "keys unspecified" from MapTransform.
- `func` applies whole to each key, even callable iterables like `nn.Sequential`.

## Implementation constraints
- `Lambda` subclasses `Transform`; its `__init__` skips super.
- `Lambdad` subclasses `MapTransform`, initialized with `keys` before building `Lambda`, so the empty-keys error precedes the func assertion; it delegates per-item work to `lambd`.
- Never assign a lambda to a name in any file.
- array.py: no new imports. dictionary.py: typing import becomes `Optional, Callable`; `Lambda` joins the array import list after `Identity`.
- Add no dependencies. Format with Black and flake8 (line length 120, E731 enabled, tests/ checked); reformat no existing lines.

## Module architecture
- array.py: append `Lambda` at end of file.
- dictionary.py: add `Lambdad` after `ConcatItemsd`, then `LambdaD` and `LambdaDict` aliases of `Lambdad` after `ConcatItemsD`, in chained style.

## Documentation
- `Lambda` docstring: summary "Apply a user-defined lambda as a transform."; example: `:emphasize-lines: 2`, (10, 2, 2) array, `func` keeps the first 4 along axis 0.
- `Lambdad` docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; `:emphasize-lines: 2`; example uses `image` and `label` with `keys='label'`; See-also MapTransform.
- docs/source/transforms.rst: add `Lambda` (8-tilde underline) before `SplitChannel` and `Lambdad` (9-tilde underline) after `ConcatItemsd`, each with `autoclass`, `:members:`, `:special-members: __call__`.

## Test requirements
- tests/test_lambda.py: `TestLambda(NumpyImageTestCase2D)`; header "Copyright 2020 MONAI Consortium".
- `test_lambda_identity`: nested `identity_func` returns input; output allclose to `identity_func(self.imt)`.
- `test_lambda_slicing`: nested `slice_func` slices axis 2 with `:6` and axis 3 with `::-2`; output allclose to `slice_func(self.imt)`.
- tests/test_lambdad.py: `TestLambdad(NumpyImageTestCase2D)`, same header; its tests mirror the Lambda tests using key `img`, `keys=data.keys()`, and `output["img"]`.
- Add no other tests.
