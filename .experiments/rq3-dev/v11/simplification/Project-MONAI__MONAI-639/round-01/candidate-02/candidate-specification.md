Lambda and Lambdad transforms

## API contracts
- `Lambda` takes required `func` (Callable, no default), stored as attribute `func`; no other arguments, overrides, or `None` default.
- Non-callable `func` raises AssertionError, message "func must be callable".
- `Lambda` call returns `func(img)`; no copy, no type check.
- `Lambdad` takes required `keys` (KeysCollection) and `func` (Callable), no defaults; stores one `Lambda` from `func` as `lambd`.
- `Lambdad` call returns a shallow copy with each key in `self.keys` set to `lambd` of its value; input unchanged.
- Missing key: KeyError from dict lookup.
- Empty keys: ValueError "keys unspecified" from MapTransform.
- `func` applies whole to each key (no per-key split or `ensure_tuple_rep`); any callable works, including callable iterables like torch `nn.Sequential`.
- Aliases `LambdaD` and `LambdaDict` name `Lambdad`.

## Workflows
1. `Lambdad` init: MapTransform init with `keys` first, then `Lambda` from `func`; empty-keys error precedes the func assertion.

## Implementation constraints
- `Lambda` subclasses `Transform`; `__init__` does not call super.
- `Lambdad` subclasses `MapTransform`, passes `keys` to its init, and delegates per-item work to `lambd`.
- array.py: no new imports; `Callable` already imported.
- dictionary.py: typing import becomes `Optional, Callable`; add `Lambda` to the `monai.transforms.utility.array` import list after `Identity`.
- Format with Black and flake8 at line length 120. flake8 selects E, does not ignore E731, and checks tests/. Never assign a lambda to a name.
- Do not reformat existing lines, including aliases.

## Module architecture
- array.py: append `Lambda` after `SimulateDelay`.
- dictionary.py: add `Lambdad` after `ConcatItemsd`, with two blank lines around it. After the `ConcatItemsD` alias line, add `LambdaD` and `LambdaDict` bound to `Lambdad` in the chained style.
- No `__all__` in utility modules; star imports in `monai/transforms/__init__.py` export new names.

## Documentation
- `Lambda` docstring: summary "Apply a user-defined lambda as a transform."; `.. code-block:: python` with `:emphasize-lines: 2`. Example: (10, 2, 2) numpy array; `func` keeps first 4 along axis 0; output shape (4, 2, 2). Args: `func: Lambda/function to be applied.`
- `Lambdad` docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; `:emphasize-lines: 2`. Example: dict with `image` and `label` (10, 2, 2) numpy arrays; `keys='label'`; output shape (4, 2, 2). Args: `keys: keys of the corresponding items to be transformed.`, then "See also: :py:class:`monai.transforms.compose.MapTransform`"; `func: Lambda/function to be applied.`
- docs/source/transforms.rst, Vanilla Transforms: `Lambda` entry before `SplitChannel`; 8-tilde underline; `autoclass` Lambda, `:members:`, `:special-members: __call__`.
- docs/source/transforms.rst, Dictionary-based Transforms: `Lambdad` entry after `ConcatItemsd`, before "Transform Adaptors"; 9-tilde underline; same directives.

## Test requirements
- tests/test_lambda.py: `TestLambda(NumpyImageTestCase2D)`; header "Copyright 2020 MONAI Consortium".
- `test_lambda_identity`: nested `identity_func`; `Lambda` output allclose to `identity_func(self.imt)`.
- `test_lambda_slicing`: nested `slice_func` slices axis 2 with `:6` and axis 3 with `::-2`; allclose to `slice_func(self.imt)`.
- tests/test_lambdad.py: `TestLambdad(NumpyImageTestCase2D)`; same header.
- `test_lambdad_identity`: data dict with key `img` set to `self.imt`; `keys=data.keys()`; nested `identity_func`; `output["img"]` allclose to `identity_func(self.imt)`.
- `test_lambdad_slicing`: as identity test, with nested `slice_func`; allclose.
- Define test functions as nested `def` inside each test method.
- No other tests; existing tests unchanged.
