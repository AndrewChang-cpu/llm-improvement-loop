Lambda and Lambdad transforms

## API contracts
- `Lambda` takes one required parameter `func` (Callable) and stores it as attribute `func`.
- A non-callable `func` raises AssertionError "func must be callable".
- Calling `Lambda` on `img` returns `func(img)` without copying or type checking.
- `Lambdad` takes required `keys` (KeysCollection) and `func` (Callable), with no defaults.
- `Lambdad` stores a `Lambda` built from `func` as attribute `lambd`.
- Calling `Lambdad` on `data` returns a shallow copy with `self.keys` entries mapped through `lambd`; input is unchanged.
- Missing keys raise KeyError; empty keys raise ValueError "keys unspecified" from MapTransform.
- `func` applies whole to each key; any callable works, including callable iterables such as torch `nn.Sequential`.

## Implementation constraints
- `Lambda` subclasses `Transform`; its `__init__` does not call super.
- `Lambdad` subclasses `MapTransform`; its `__init__` initializes MapTransform with `keys` first, so the empty-keys error precedes the func assertion.
- `Lambdad` delegates per-item work to `lambd`, adding no callable logic.
- array.py: append `Lambda` at end of file, adding no imports.
- dictionary.py: typing import becomes `Optional, Callable`; add `Lambda` to the array import list after `Identity`; add `Lambdad` after `ConcatItemsd`, then aliases `LambdaD` and `LambdaDict` bound to `Lambdad` after `ConcatItemsD`, in the existing chained style.
- Add no dependencies. Format with Black and flake8 (line length 120; E selected; E731 not ignored, so never assign a lambda to a name; tests/ checked). Reformat no existing lines, including aliases.

## Documentation
- `Lambda` docstring: summary "Apply a user-defined lambda as a transform."; example with `:emphasize-lines: 2` on a (10, 2, 2) array, `func` keeping the first 4 along axis 0.
- `Lambdad` docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; `:emphasize-lines: 2`; example uses `image` and `label` with `keys='label'`; See-also MapTransform.
- docs/source/transforms.rst: add `Lambda` before `SplitChannel` (8-tilde underline) and `Lambdad` after `ConcatItemsd` (9-tilde underline), each with autoclass, `:members:`, and `:special-members: __call__`.

## Test requirements
- tests/test_lambda.py: `TestLambda(NumpyImageTestCase2D)`; header "Copyright 2020 MONAI Consortium".
- `test_lambda_identity`: nested `identity_func` returns its input; output allclose to `identity_func(self.imt)`.
- `test_lambda_slicing`: nested `slice_func` slices axis 2 with `:6` and axis 3 with `::-2`; output allclose to `slice_func(self.imt)`.
- tests/test_lambdad.py: `TestLambdad(NumpyImageTestCase2D)`, same header; `test_lambdad_identity` and `test_lambdad_slicing` mirror Lambda tests with key `img`, `keys=data.keys()`, comparing `output["img"]`.
- No other test changes.
