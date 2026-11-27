Lambda and Lambdad transforms

## API contracts
- `Lambda` takes required parameter `func` (Callable), with no default or other optional arguments; stores it as attribute `func`.
- A non-callable `func` raises AssertionError with message "func must be callable".
- Calling `Lambda` with `img` returns `func(img)`; no copy and no type check.
- `Lambdad` takes required parameters `keys` (KeysCollection) and `func` (Callable), with no defaults.
- `Lambdad` stores one `Lambda` built from `func` in attribute `lambd`.
- Calling `Lambdad` with `data` returns a shallow copy where each key in `self.keys` is set to `lambd` of its value; the input is unchanged.
- Missing keys raise KeyError from the dictionary lookup.
- Empty keys raise ValueError "keys unspecified" from MapTransform.
- `func` is applied whole to each key; no per-key splitting.
- `func` may be any callable, including callable iterables such as torch `nn.Sequential`.
- Aliases `LambdaD` and `LambdaDict` name `Lambdad`.

## Workflows
1. `Lambdad` initialization runs MapTransform initialization with `keys` first, then builds `Lambda`; the empty-keys error precedes the func assertion.

## Implementation constraints
- `Lambda` subclasses `Transform`; its `__init__` does not call super.
- `Lambdad` subclasses `MapTransform`; its `__init__` calls MapTransform initialization with `keys`.
- `Lambdad` delegates per-item work to `lambd`; no duplicate callable logic.
- Never assign a lambda to a name in any file.
- array.py: add no imports; `Callable` is already imported.
- dictionary.py: typing import becomes `Optional, Callable`; add `Lambda` to the `monai.transforms.utility.array` import list after `Identity`.
- No new dependencies.
- Format with Black and flake8 at line length 120; flake8 selects E, does not ignore E731, and checks tests/.
- Do not reformat existing lines, including alias lines.

## Module architecture
- array.py: append `Lambda` at end of file, after `SimulateDelay`.
- dictionary.py: add `Lambdad` after `ConcatItemsd`, separated by two blank lines.
- dictionary.py alias block: after `ConcatItemsD`, add `LambdaD` and `LambdaDict` bound to `Lambdad`, in the existing chained style.

## Documentation
- `Lambda` docstring: summary "Apply a user-defined lambda as a transform."; code-block example with `:emphasize-lines: 2` using a (10, 2, 2) array, where `func` keeps the first 4 along axis 0. Args: `func: Lambda/function to be applied.`
- `Lambdad` docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; `:emphasize-lines: 2`; example uses `image` and `label` with `keys='label'`. Args: `keys` and `func` as in the contracts, plus a See-also reference to :py:class:`monai.transforms.compose.MapTransform`.
- docs/source/transforms.rst, Vanilla Transforms: add `Lambda` before `SplitChannel` with an 8-tilde underline and `autoclass` directives (`:members:`, `:special-members: __call__`).
- docs/source/transforms.rst, Dictionary-based Transforms: add `Lambdad` after `ConcatItemsd` with a 9-tilde underline and the same directives.

## Test requirements
- tests/test_lambda.py: `TestLambda(NumpyImageTestCase2D)`; header "Copyright 2020 MONAI Consortium".
- `test_lambda_identity`: nested `identity_func` returns its input; output allclose to `identity_func(self.imt)`.
- `test_lambda_slicing`: nested `slice_func` slices axis 2 with `:6` and axis 3 with `::-2`; output allclose to `slice_func(self.imt)`.
- tests/test_lambdad.py: `TestLambdad(NumpyImageTestCase2D)`; same header.
- `test_lambdad_identity`: data dict with key `img` set to `self.imt`, `keys=data.keys()`, nested `identity_func`; `output["img"]` allclose to `identity_func(self.imt)`.
- `test_lambdad_slicing`: as the identity test, with nested `slice_func`.
- No other tests; existing tests unchanged.
