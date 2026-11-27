Lambda and Lambdad transforms

## API contracts
- `Lambda`: required `func` (Callable, no default), stored as `func`; no other arguments, call-time overrides, or `None` default.
- Non-callable `func` raises AssertionError "func must be callable".
- `Lambda` call takes `img`, returns `func(img)`; no copy, no type check.
- `Lambdad`: required `keys` (KeysCollection) and `func` (Callable), no defaults.
- `Lambdad` stores one `Lambda` built from `func` in attribute `lambd`.
- `Lambdad` call takes `data`; returns a shallow copy with each key in `self.keys` set to `lambd` of its value; input unchanged.
- Missing key: KeyError from dict lookup; no added check.
- Empty keys: ValueError "keys unspecified" from MapTransform, raised before the func assertion.
- `func` applies whole to each key (no per-key split or `ensure_tuple_rep`); any callable, including callable iterables such as torch `nn.Sequential`.

## Implementation constraints
- `Lambda` subclasses `Transform`; `__init__` does not call super.
- `Lambdad` subclasses `MapTransform`; `__init__` calls MapTransform init with `keys` first, then `Lambda` from `func`.
- `Lambdad` delegates to `lambd`; no duplicate callable logic.
- No new imports or dependencies in array.py (`Callable` already imported).
- dictionary.py: typing import becomes `Optional, Callable`; add `Lambda` to the `monai.transforms.utility.array` import list after `Identity`.
- Black and flake8 at line length 120; flake8 selects E, does not ignore E731, and checks tests/.
- Do not assign a lambda to a name in any file.
- Do not reformat existing lines, including alias lines.

## Module architecture
- monai/transforms/utility/array.py: append `Lambda` at end of file, after `SimulateDelay`.
- monai/transforms/utility/dictionary.py: add `Lambdad` after `ConcatItemsd`, with two blank lines before it and before the alias block.
- dictionary.py alias block: after `ConcatItemsD`, add `LambdaD` and `LambdaDict` bound to `Lambdad`, in the existing chained style.
- Star imports in `monai/transforms/__init__.py` export the new names; utility modules define no `__all__`.

## Documentation
- `Lambda` docstring: summary "Apply a user-defined lambda as a transform."; `.. code-block:: python` with `:emphasize-lines: 2`.
- `Lambda` example: (10, 2, 2) array; `func` keeps first 4 along axis 0; output shape (4, 2, 2).
- `Lambda` Args: `func: Lambda/function to be applied.`
- `Lambdad` docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; `:emphasize-lines: 2`.
- `Lambdad` example: `image` and `label` (10, 2, 2) arrays; `keys='label'`; output shape (4, 2, 2).
- `Lambdad` Args: `keys: keys of the corresponding items to be transformed.`, then "See also: :py:class:`monai.transforms.compose.MapTransform`"; `func: Lambda/function to be applied.`
- docs/source/transforms.rst: `Lambda` entry before `SplitChannel` (8-tilde underline) and `Lambdad` entry after `ConcatItemsd`, before the blank lines preceding "Transform Adaptors" (9-tilde underline); both use `autoclass`, `:members:`, and `:special-members: __call__`.

## Test requirements
- tests/test_lambda.py: `TestLambda(NumpyImageTestCase2D)`; header "Copyright 2020 MONAI Consortium".
- `test_lambda_identity`: nested `identity_func` returns input; `Lambda` output allclose to `identity_func(self.imt)`.
- `test_lambda_slicing`: nested `slice_func` slices axis 2 with `:6` and axis 3 with `::-2`; allclose to `slice_func(self.imt)`.
- tests/test_lambdad.py: `TestLambdad(NumpyImageTestCase2D)`; same header.
- `test_lambdad_identity`: data dict with key `img` set to `self.imt`; `keys=data.keys()`; nested `identity_func`; `output["img"]` allclose to `identity_func(self.imt)`.
- `test_lambdad_slicing`: as identity test, with nested `slice_func`; allclose.
- Test functions are nested defs. No other tests; no existing tests changed.
