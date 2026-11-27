Lambda and Lambdad transforms

## API contracts
- `Lambda` takes only required `func` (Callable), stored as attribute `func`.
- A non-callable `func` raises AssertionError "func must be callable".
- Calling `Lambda` on `img` returns `func(img)`, with no copy or type check.
- `Lambdad` takes required `keys` (KeysCollection) and `func` (Callable), no defaults.
- `Lambdad` stores one `Lambda` built from `func` in attribute `lambd`.
- Calling `Lambdad` on `data` returns a shallow copy with each key in `self.keys` mapped through `lambd`, input unchanged.
- Missing keys raise KeyError. Empty keys raise ValueError "keys unspecified" from MapTransform.
- `func` applies whole to each key; any callable works, including torch `nn.Sequential`.
- Aliases `LambdaD` and `LambdaDict` name `Lambdad`.

## Workflows
1. `Lambdad` initializes MapTransform with `keys`, then builds `Lambda`; the empty-keys error precedes the func assertion.

## Implementation constraints
- `Lambda` subclasses `Transform` and its `__init__` does not call super.
- `Lambdad` subclasses `MapTransform`, passes `keys` to its initializer, and delegates per-item work to `lambd`.
- Never assign a lambda to a name in any file.
- array.py: add no imports. dictionary.py: typing import becomes `Optional, Callable`; add `Lambda` to the array import list after `Identity`.
- No new dependencies. Format with Black and flake8 (line length 120, E731 enabled, tests/ checked). Do not reformat existing lines, including aliases.

## Module architecture
- array.py: append `Lambda` at end of file.
- dictionary.py: add `Lambdad` after `ConcatItemsd`, then `LambdaD` and `LambdaDict` bound to `Lambdad` after `ConcatItemsD`.

## Documentation
- `Lambda` docstring: summary "Apply a user-defined lambda as a transform."; example with `:emphasize-lines: 2` on a (10, 2, 2) array, `func` keeping the first 4 along axis 0.
- `Lambdad` docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; `:emphasize-lines: 2`; example uses `image` and `label` with `keys='label'`; See-also reference to MapTransform.
- docs/source/transforms.rst: add `Lambda` before `SplitChannel` (8-tilde underline) and `Lambdad` after `ConcatItemsd` (9-tilde underline), each with `autoclass`, `:members:`, `:special-members: __call__`.

## Test requirements
- tests/test_lambda.py: `TestLambda(NumpyImageTestCase2D)`; header "Copyright 2020 MONAI Consortium".
- `test_lambda_identity`: nested `identity_func` returns its input; output allclose to `identity_func(self.imt)`.
- `test_lambda_slicing`: nested `slice_func` slices axis 2 with `:6` and axis 3 with `::-2`; output allclose to `slice_func(self.imt)`.
- tests/test_lambdad.py: `TestLambdad(NumpyImageTestCase2D)`, same header; `test_lambdad_identity` and `test_lambdad_slicing` mirror the Lambda tests, using key `img`, `keys=data.keys()`, and comparing `output["img"]`.
