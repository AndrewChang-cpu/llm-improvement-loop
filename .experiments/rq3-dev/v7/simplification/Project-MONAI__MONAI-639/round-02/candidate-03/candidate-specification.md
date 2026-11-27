Lambda and Lambdad transforms

## API contracts
- `Lambda`: subclass of `Transform`; required parameter `func`, annotated `Callable`, not `Optional`, no default.
- `Lambda` stores `func` unchanged as attribute `func`. A non-callable `func` raises `AssertionError` with message `func must be callable`.
- `Lambda.__call__` takes `img` and returns `func` applied to `img`, without copying.
- `Lambdad`: subclass of `MapTransform`; required parameters `keys: KeysCollection`, then `func: Callable` with no default.
- `Lambdad` passes `keys` to the inherited `MapTransform` initializer and stores one `Lambda` built from `func` as `lambd`.
- `func` is one callable applied to every key, never split, even if iterable (e.g. `torch.nn.Sequential`). Lists or tuples of callables fail with the `AssertionError` from `Lambda`.
- `Lambdad.__call__` takes `data`, shallow-copies it, applies `lambd` to each key's value in key order, and returns the copy. Missing keys raise `KeyError`; the input is unchanged.

## Implementation constraints
- Import `Callable` (from `typing`) and `Lambda` (from `monai.transforms.utility.array`) into `dictionary.py`.
- Do not call `ensure_tuple_rep` or check the length of `func`; both treat iterable callables as sequences.
- Rely on inherited `MapTransform` keys handling; add no validation.
- Black and flake8 line length: 120.

## Module architecture
- `monai/transforms/utility/array.py`: `Lambda` appended after `SimulateDelay`.
- `monai/transforms/utility/dictionary.py`: `Lambdad` after `ConcatItemsd`, before the aliases; alias line `LambdaD = LambdaDict = Lambdad` follows the `ConcatItemsd` alias.
- Add no `__all__` or export lines.

## Documentation
- `Lambda` docstring: summary `Apply a user-defined lambda as a transform.`; Args entry `func: Lambda/function to be applied.`
- `Lambda` example: ones array of shape (10, 2, 2); `func` keeps the first 4 along axis 0; printed shape (4, 2, 2).
- `Lambdad` docstring: summary `Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`.`; Args text as in neighbors.
- `Lambdad` example: `image` and `label` arrays of shape (10, 2, 2); applies to `label`; printed shape (4, 2, 2).
- `docs/source/transforms.rst`: `Lambda` autoclass after `SimulateDelay` in Vanilla Transforms; `Lambdad` autoclass after `ConcatItemsd` in Dictionary-based Transforms.

## Test requirements
- `tests/test_lambda.py`: class `TestLambda` subclassing `NumpyImageTestCase2D` from `tests.utils`; use `self.imt`.
- `test_lambda_identity` (identity) and `test_lambda_slicing` (slice `[:, :, :6, ::-2]`) compare `np.allclose` against a direct call.
- `tests/test_lambdad.py`: class `TestLambdad` subclassing `NumpyImageTestCase2D`; data dict with key `img` set to `self.imt`.
- `test_lambdad_identity` and `test_lambdad_slicing`: same functions; keys from `data.keys()`; compare the `img` item.
- Use the license header and `unittest.main()` guard of `tests/test_identity.py`.
- Pass numpy arrays only; no list inputs or list-of-callables tests.
