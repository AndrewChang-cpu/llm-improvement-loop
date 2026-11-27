Lambda and Lambdad transforms

## API contracts
- `Lambda` takes one required argument, `func` (Callable), stored as attribute `func`. A non-callable `func` raises AssertionError "func must be callable".
- Calling `Lambda` on `img` returns `func(img)`; no copy, no type check.
- `Lambdad` takes required `keys` (KeysCollection) and `func` (Callable), with no defaults. It stores one `Lambda` built from `func` in attribute `lambd`.
- Calling `Lambdad` on `data` returns a shallow copy with each key in `self.keys` set to `lambd` of its value; input unchanged.
- Missing keys raise KeyError from the dictionary lookup. Empty keys raise ValueError "keys unspecified" from MapTransform, before the func assertion.
- `func` is applied whole to each key. It may be any callable, including callable iterables such as torch `nn.Sequential`.
- Aliases `LambdaD` and `LambdaDict` name `Lambdad`.

## Implementation constraints
- `Lambda` subclasses `Transform`; its `__init__` does not call super.
- `Lambdad` subclasses `MapTransform`, calls its initialization with `keys` first, then builds `Lambda`.
- `Lambdad` delegates per-item work to `lambd`; no duplicate callable logic.
- Never assign a lambda to a name in any file.
- array.py: add no imports; `Callable` is already imported.
- dictionary.py: typing import becomes `Optional, Callable`; add `Lambda` to the `monai.transforms.utility.array` import list after `Identity`.
- Add no dependencies. Format with Black and flake8 (line length 120, select E, do not ignore E731, check tests/). Leave existing lines unformatted, including aliases.

## Module architecture
- array.py: append `Lambda` at end of file, after `SimulateDelay`.
- dictionary.py: add `Lambdad` after `ConcatItemsd`, separated by two blank lines; add `LambdaD` and `LambdaDict` aliases bound to `Lambdad` in the chained style.

## Documentation
- `Lambda` docstring: summary "Apply a user-defined lambda as a transform."; `:emphasize-lines: 2` example on a (10, 2, 2) array where `func` keeps the first 4 along axis 0; Args `func: Lambda/function to be applied.`
- `Lambdad` docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; `:emphasize-lines: 2` example with `image`, `label` and `keys='label'`; Args `keys` and `func`; See-also :py:class:`monai.transforms.compose.MapTransform`.
- docs/source/transforms.rst: add `Lambda` before `SplitChannel` in Vanilla Transforms (8-tilde underline) and `Lambdad` after `ConcatItemsd` in Dictionary-based Transforms (9-tilde underline). Both use `autoclass` with `:members:` and `:special-members: __call__`.

## Test requirements
- tests/test_lambda.py: `TestLambda(NumpyImageTestCase2D)`, header "Copyright 2020 MONAI Consortium". `test_lambda_identity`: nested `identity_func` returns its input; output allclose to `identity_func(self.imt)`. `test_lambda_slicing`: nested `slice_func` slices axis 2 with `:6` and axis 3 with `::-2`; output allclose to `slice_func(self.imt)`.
- tests/test_lambdad.py: `TestLambdad(NumpyImageTestCase2D)`, same header. `test_lambdad_identity`: data dict with key `img` set to `self.imt`, `keys=data.keys()`, nested `identity_func`; `output["img"]` allclose to `identity_func(self.imt)`. `test_lambdad_slicing`: as the identity test, with nested `slice_func`.
- No other tests; existing tests unchanged.
