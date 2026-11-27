Lambda and Lambdad transforms

## API contracts
- `Lambda(func)`: `func: Callable`, required, no default; stores attribute `func`.
- `Lambda` with non-callable `func`: AssertionError, message "func must be callable".
- `Lambda.__call__(img)`: returns `func(img)`; no copy, no type check.
- `Lambdad(keys, func)`: `keys: KeysCollection`, `func: Callable`; both required, no defaults.
- `Lambdad` stores one `Lambda(func)` in attribute `lambd`.
- `Lambdad.__call__(data)`: returns shallow copy of `data`; each key in `self.keys` set to `lambd` of its value; input unchanged.
- Missing key in `data`: KeyError from dict lookup; no check added.
- Empty keys: ValueError "keys unspecified" from MapTransform, raised before the `func` check.
- `func` is always one callable; no split per key, no `ensure_tuple_rep`; per-key fan-out comes only from `keys`.
- Callable iterable `func` (e.g. torch `nn.Sequential`) applied whole to each key.
- Aliases: `LambdaD` and `LambdaDict` name `Lambdad`.

## Workflows
1. `Lambdad` init: MapTransform init with `keys` first, then build `Lambda(func)`.
2. `Lambdad` call: copy input, then apply `lambd` to each key in `self.keys` in order.

## Implementation constraints
- `Lambda` subclasses `Transform`; `__init__` does not call super.
- `Lambdad` subclasses `MapTransform`; `__init__` calls `super().__init__(keys)`.
- `Lambdad` delegates per-item work to `lambd`; do not reimplement callable logic.
- array.py: no new imports; `Callable` already imported.
- dictionary.py: change typing import to `Optional, Callable`.
- dictionary.py: add `Lambda` to the `monai.transforms.utility.array` import block after `Identity`.
- No new dependencies; `Lambda` has no optional arguments, call-time overrides, or `None` default.
- Black and flake8, line length 120.
- Do not reformat or re-space existing lines, including alias lines.

## Module architecture
- monai/transforms/utility/array.py: append `Lambda` at end of file, after `SimulateDelay`.
- monai/transforms/utility/dictionary.py: add `Lambdad` after `ConcatItemsd`; two blank lines before `class Lambdad` and before the alias block.
- dictionary.py alias block: append `LambdaD = LambdaDict = Lambdad` after the `ConcatItemsD` line.
- Utility modules define no `__all__`; `monai/transforms/__init__.py` star imports export both names.

## Documentation
- `Lambda` docstring: summary "Apply a user-defined lambda as a transform."; `.. code-block:: python` with `:emphasize-lines: 2`.
- `Lambda` example: numpy array shape (10, 2, 2); func keeps first 4 along axis 0; output shape (4, 2, 2).
- `Lambda` Args: `func: Lambda/function to be applied.`
- `Lambdad` docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; `:emphasize-lines: 2`.
- `Lambdad` example: dict with `image` and `label` numpy arrays shape (10, 2, 2); `Lambdad(keys='label', ...)`; output shape (4, 2, 2).
- `Lambdad` Args: `keys: keys of the corresponding items to be transformed.`, then "See also: :py:class:`monai.transforms.compose.MapTransform`"; `func: Lambda/function to be applied.`
- docs/source/transforms.rst, Vanilla Transforms: `Lambda` entry before `SplitChannel`; 8-tilde underline; `autoclass` Lambda, `:members:`, `:special-members: __call__`.
- docs/source/transforms.rst, Dictionary-based Transforms: `Lambdad` entry after `ConcatItemsd`, before the blank lines preceding "Transform Adaptors"; 9-tilde underline; same format.

## Test requirements
- tests/test_lambda.py: `TestLambda(NumpyImageTestCase2D)`; Apache header "Copyright 2020 MONAI Consortium".
- `test_lambda_identity`: identity func; `Lambda` output allclose to func applied to `self.imt`.
- `test_lambda_slicing`: func slices axis 2 with `:6` and axis 3 with step `::-2`; allclose as above.
- tests/test_lambdad.py: `TestLambdad(NumpyImageTestCase2D)`; same header.
- `test_lambdad_identity`: data `{"img": self.imt}`; `keys=data.keys()`; identity func; `output["img"]` allclose to func applied to `self.imt`.
- `test_lambdad_slicing`: same as identity with slicing func; allclose.
- No other tests; no list-of-callables tests; no existing tests changed.
