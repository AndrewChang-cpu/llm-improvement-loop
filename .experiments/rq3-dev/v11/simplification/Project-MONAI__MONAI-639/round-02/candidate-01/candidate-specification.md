Lambda and Lambdad transforms

## API contracts
- `Lambda` takes required `func` (Callable) only; stores it as attribute `func`.
- A non-callable `func` raises AssertionError "func must be callable".
- Calling `Lambda` with `img` returns `func(img)`; no copy or type check.
- `Lambdad` takes required `keys` (KeysCollection) and `func` (Callable).
- `Lambdad` stores one `Lambda` built from `func` in attribute `lambd`.
- Calling `Lambdad` with `data` returns a shallow copy with each key in `self.keys` set to `lambd` of its value; input unchanged.
- Missing keys raise KeyError; empty keys raise ValueError "keys unspecified" from MapTransform.
- `func` applies whole to each key and may be any callable, including torch `nn.Sequential`.
- Aliases `LambdaD` and `LambdaDict` name `Lambdad`.

## Workflows
1. `Lambdad` initializes MapTransform with `keys` first, then builds `Lambda`; the empty-keys error precedes the func assertion.

## Implementation constraints
- `Lambda` subclasses `Transform` and its `__init__` does not call super. `Lambdad` subclasses `MapTransform` and calls its initialization with `keys`.
- `Lambdad` delegates per-item work to `lambd`; no duplicate callable logic.
- Never assign a lambda to a name in any file.
- array.py: add no imports; `Callable` is already imported.
- dictionary.py: typing import becomes `Optional, Callable`; add `Lambda` to the `monai.transforms.utility.array` import list after `Identity`.
- No new dependencies. Format with Black and flake8 at line length 120 (flake8 selects E, does not ignore E731, checks tests/).
- Do not reformat existing lines.

## Module architecture
- array.py: append `Lambda` at end of file, after `SimulateDelay`.
- dictionary.py: add `Lambdad` after `ConcatItemsd`, separated by two blank lines.
- dictionary.py alias block: add `LambdaD` and `LambdaDict` bound to `Lambdad` after `ConcatItemsD`, in the chained style.

## Documentation
- `Lambda` docstring: summary "Apply a user-defined lambda as a transform."; example with `:emphasize-lines: 2` on a (10, 2, 2) array, where `func` keeps the first 4 along axis 0; argument `func: Lambda/function to be applied.`
- `Lambdad` docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; `:emphasize-lines: 2`; example with `image` and `label`, `keys='label'`; args `keys` and `func` as above; See-also :py:class:`monai.transforms.compose.MapTransform`.
- docs/source/transforms.rst: add `Lambda` under Vanilla Transforms before `SplitChannel`, and `Lambdad` under Dictionary-based Transforms after `ConcatItemsd`; use 8-tilde and 9-tilde underlines, with `autoclass` directives (`:members:`, `:special-members: __call__`).

## Test requirements
- tests/test_lambda.py: `TestLambda(NumpyImageTestCase2D)`; header "Copyright 2020 MONAI Consortium".
- `test_lambda_identity`: nested `identity_func` returns its input; output allclose to `identity_func(self.imt)`.
- `test_lambda_slicing`: nested `slice_func` slices axis 2 with `:6` and axis 3 with `::-2`; output allclose to `slice_func(self.imt)`.
- tests/test_lambdad.py: `TestLambdad(NumpyImageTestCase2D)`; same header.
- `test_lambdad_identity`: data dict with key `img` set to `self.imt`, `keys=data.keys()`, nested `identity_func`; `output["img"]` allclose to `identity_func(self.imt)`.
- `test_lambdad_slicing`: as the identity test, with nested `slice_func`.
- Existing tests stay unchanged; add no other tests.
