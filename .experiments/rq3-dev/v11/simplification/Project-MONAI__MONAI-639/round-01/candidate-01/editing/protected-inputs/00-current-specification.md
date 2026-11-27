Lambda and Lambdad transforms

## API contracts
- `Lambda`: parameter `func`, type Callable, required, no default; stores attribute `func`.
- `Lambda`: no optional arguments, no call-time overrides, no `None` default.
- `Lambda`: non-callable `func` raises AssertionError, message "func must be callable".
- `Lambda` call takes `img`; returns `func(img)`; no copy, no type check.
- `Lambdad`: parameters `keys` (KeysCollection) and `func` (Callable), both required, no defaults.
- `Lambdad` stores one `Lambda` built from `func` in attribute `lambd`.
- `Lambdad` call takes `data`; returns a shallow copy with each key in `self.keys` set to `lambd` of its value; input unchanged.
- Missing key: KeyError from dict lookup; no added check.
- Empty keys: ValueError "keys unspecified" from MapTransform.
- `func` is applied whole to each key; no per-key split, no `ensure_tuple_rep`.
- `func` may be any callable, including callable iterables such as torch `nn.Sequential`.
- Aliases: `LambdaD` and `LambdaDict` name `Lambdad`.

## Workflows
1. `Lambdad` init: MapTransform init with `keys` first, then build `Lambda` from `func`; empty-keys error precedes the func assertion.

## Implementation constraints
- `Lambda` subclasses `Transform`; `__init__` does not call super.
- `Lambdad` subclasses `MapTransform`; `__init__` calls MapTransform init with `keys`.
- `Lambdad` delegates per-item work to `lambd`; no duplicate callable logic.
- array.py: no new imports; `Callable` already imported.
- dictionary.py: typing import becomes `Optional, Callable`.
- dictionary.py: add `Lambda` to the `monai.transforms.utility.array` import list after `Identity`.
- No new dependencies.
- Format with Black and flake8 at line length 120.
- flake8 selects E and does not ignore E731; it checks tests/ too.
- Do not assign a lambda to a name in any file.
- Do not reformat or re-space existing lines, including alias lines.

## Module architecture
- monai/transforms/utility/array.py: append `Lambda` at end of file, after `SimulateDelay`.
- monai/transforms/utility/dictionary.py: add `Lambdad` after `ConcatItemsd`; two blank lines before `Lambdad` and before the alias block.
- dictionary.py alias block: after the `ConcatItemsD` line, add `LambdaD` and `LambdaDict` bound to `Lambdad`, in the existing chained style.
- Utility modules define no `__all__`; `monai/transforms/__init__.py` star imports export the new names.

## Documentation
- `Lambda` docstring: summary "Apply a user-defined lambda as a transform."; `.. code-block:: python` with `:emphasize-lines: 2`.
- `Lambda` example: (10, 2, 2) numpy array; `func` keeps first 4 along axis 0; output shape (4, 2, 2).
- `Lambda` Args: `func: Lambda/function to be applied.`
- `Lambdad` docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; `:emphasize-lines: 2`.
- `Lambdad` example: dict with `image` and `label` (10, 2, 2) numpy arrays; `keys='label'`; output shape (4, 2, 2).
- `Lambdad` Args: `keys: keys of the corresponding items to be transformed.`, then "See also: :py:class:`monai.transforms.compose.MapTransform`"; `func: Lambda/function to be applied.`
- docs/source/transforms.rst, Vanilla Transforms: `Lambda` entry before `SplitChannel`; 8-tilde underline; `autoclass` Lambda, `:members:`, `:special-members: __call__`.
- docs/source/transforms.rst, Dictionary-based Transforms: `Lambdad` entry after `ConcatItemsd`, before the blank lines preceding "Transform Adaptors"; 9-tilde underline; same directives.

## Test requirements
- tests/test_lambda.py: `TestLambda(NumpyImageTestCase2D)`; header "Copyright 2020 MONAI Consortium".
- `test_lambda_identity`: nested `identity_func` returns input; `Lambda` output allclose to `identity_func(self.imt)`.
- `test_lambda_slicing`: nested `slice_func` slices axis 2 with `:6` and axis 3 with `::-2`; allclose to `slice_func(self.imt)`.
- tests/test_lambdad.py: `TestLambdad(NumpyImageTestCase2D)`; same header.
- `test_lambdad_identity`: data dict with key `img` set to `self.imt`; `keys=data.keys()`; nested `identity_func`; `output["img"]` allclose to `identity_func(self.imt)`.
- `test_lambdad_slicing`: as identity test, with nested `slice_func`; allclose.
- Define test functions with nested `def` inside each test method; never assign a lambda to a name.
- No other tests; no existing tests changed.
