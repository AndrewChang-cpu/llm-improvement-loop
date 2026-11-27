Lambda and Lambdad transforms

## API contracts
- `Lambda` takes required parameter `func` (Callable) and no other arguments; stores it as attribute `func`.
- A non-callable `func` raises AssertionError "func must be callable".
- Calling `Lambda` on `img` returns `func(img)`, with no copy and no type check.
- `Lambdad` takes required parameters `keys` (KeysCollection) and `func` (Callable), with no defaults.
- `Lambdad` stores one `Lambda` built from `func` in attribute `lambd`.
- Calling `Lambdad` on `data` returns a shallow copy with each key in `self.keys` set to `lambd` of its value; the input is unchanged.
- Missing keys raise KeyError from the dictionary lookup. Empty keys raise ValueError "keys unspecified" from MapTransform.
- `func` is applied whole to each key. It may be any callable, including callable iterables such as torch `nn.Sequential`.
- Aliases `LambdaD` and `LambdaDict` name `Lambdad`.

## Workflows
1. `Lambdad` initialization runs MapTransform initialization with `keys` first, then builds `Lambda`; the empty-keys error precedes the func assertion.

## Implementation constraints
- `Lambda` subclasses `Transform` and its `__init__` does not call super.
- `Lambdad` subclasses `MapTransform` and its `__init__` calls MapTransform initialization with `keys`.
- `Lambdad` delegates per-item work to `lambd`; no duplicate callable logic.
- Never assign a lambda to a name in any file.
- array.py: add no imports. dictionary.py: typing import becomes `Optional, Callable`; add `Lambda` to the array import list after `Identity`.
- No new dependencies. Format with Black and flake8 at line length 120 (flake8 selects E, does not ignore E731, and checks tests/). Do not reformat existing lines, including alias lines.

## Module architecture
- array.py: append `Lambda` at end of file.
- dictionary.py: add `Lambdad` after `ConcatItemsd`, then `LambdaD` and `LambdaDict` bound to `Lambdad` after `ConcatItemsD`, in the existing chained style.

## Documentation
- `Lambda` docstring: summary "Apply a user-defined lambda as a transform."; example with `:emphasize-lines: 2` on a (10, 2, 2) array where `func` keeps the first 4 along axis 0.
- `Lambdad` docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; `:emphasize-lines: 2`; example uses `image` and `label` with `keys='label'`; See-also reference to MapTransform.
- docs/source/transforms.rst: add `Lambda` before `SplitChannel` (8-tilde underline) and `Lambdad` after `ConcatItemsd` (9-tilde underline), each with `autoclass`, `:members:`, and `:special-members: __call__`.

## Test requirements
- tests/test_lambda.py: `TestLambda(NumpyImageTestCase2D)`; header "Copyright 2020 MONAI Consortium".
- `test_lambda_identity`: nested `identity_func` returns its input; output allclose to `identity_func(self.imt)`.
- `test_lambda_slicing`: nested `slice_func` slices axis 2 with `:6` and axis 3 with `::-2`; output allclose to `slice_func(self.imt)`.
- tests/test_lambdad.py: `TestLambdad(NumpyImageTestCase2D)`, same header; `test_lambdad_identity` and `test_lambdad_slicing` mirror the Lambda tests, using data dict key `img` with `keys=data.keys()`, comparing `output["img"]`.
- No other tests; existing tests unchanged.
