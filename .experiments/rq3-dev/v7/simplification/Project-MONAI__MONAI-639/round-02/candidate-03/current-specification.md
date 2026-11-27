Lambda and Lambdad transforms

## API contracts
- `Lambda`: subclass of `Transform`; required parameter `func`, annotated `Callable`, not `Optional`, no default.
- `Lambda` stores `func` unchanged as attribute `func`; a non-callable `func` raises `AssertionError` with message `func must be callable`.
- `Lambda.__call__` takes `img` and returns `func` applied to `img`; no other processing, no copy.
- `Lambdad`: subclass of `MapTransform`; required parameters `keys: KeysCollection` then `func: Callable`, no default for `func`.
- `Lambdad` passes `keys` to the inherited `MapTransform` initializer, then stores one `Lambda` built from `func` as attribute `lambd`.
- `func` is one callable applied to every key, never split per key, even if iterable (e.g. `torch.nn.Sequential`).
- Lists or tuples of callables are not accepted; the `AssertionError` from `Lambda` propagates.
- `Lambdad.__call__` takes `data`: shallow-copies it, replaces each key's value with `lambd` applied to it in key order, returns the copy.
- A missing key raises `KeyError`; the input dict is not modified.

## Implementation constraints
- Import `Callable` (from `typing`) and `Lambda` (from `monai.transforms.utility.array`) into `dictionary.py`.
- Do not call `ensure_tuple_rep` or add a length check on `func`; it would treat iterable callables as sequences.
- Use the inherited `MapTransform` keys handling; write no keys validation.
- Black and flake8 line length: 120.

## Module architecture
- `monai/transforms/utility/array.py`: `Lambda` class, appended after `SimulateDelay`.
- `monai/transforms/utility/dictionary.py`: `Lambdad` class after `ConcatItemsd`, before the alias block.
- Alias line `LambdaD = LambdaDict = Lambdad` follows the `ConcatItemsd` alias line.
- Utility modules define no `__all__`; add no export lines.

## Documentation
- `Lambda` docstring: summary `Apply a user-defined lambda as a transform.`; Args entry `func: Lambda/function to be applied.`
- `Lambda` example: ndarray of ones, shape (10, 2, 2); `func` keeps the first 4 along axis 0; printed shape (4, 2, 2).
- `Lambdad` docstring: summary `Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`.`; `keys` Args text as in neighbors; `func` as in `Lambda`.
- `Lambdad` example: dict with `image` and `label` ndarrays of shape (10, 2, 2); key `label`; printed label shape (4, 2, 2).
- `docs/source/transforms.rst`: `Lambda` autoclass entry in Vanilla Transforms after `SimulateDelay`, before `SplitChannel`.
- `docs/source/transforms.rst`: `Lambdad` autoclass entry in Dictionary-based Transforms after `ConcatItemsd`, before Transform Adaptors.

## Test requirements
- `tests/test_lambda.py`: class `TestLambda` subclassing `NumpyImageTestCase2D` from `tests.utils`; use `self.imt`.
- `test_lambda_identity`: identity function; `np.allclose` against direct call.
- `test_lambda_slicing`: slice `[:, :, :6, ::-2]`; `np.allclose` against direct call.
- `tests/test_lambdad.py`: class `TestLambdad` subclassing `NumpyImageTestCase2D`; data dict with key `img` set to `self.imt`.
- `test_lambdad_identity` and `test_lambdad_slicing`: same two functions; keys from `data.keys()`; compare the `img` item.
- Use the license header and `unittest.main()` guard of `tests/test_identity.py`.
- Pass numpy arrays only; no list inputs; no list-of-callables tests.
