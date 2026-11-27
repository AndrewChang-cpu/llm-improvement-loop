Lambda and Lambdad transforms

## API contracts
- `Lambda`: subclass of `Transform`; required constructor parameter `func`, annotated `Callable`, not `Optional`, no default.
- `Lambda` constructor: stores `func` unchanged as attribute `func`; a non-callable `func` raises `AssertionError` with message `func must be callable`.
- `Lambda.__call__` returns `func(img)` for input `img`; no other processing or copy.
- `Lambdad`: subclass of `MapTransform`; constructor parameters `keys: KeysCollection`, then `func: Callable`, both required.
- `Lambdad` constructor: passes `keys` to the inherited `MapTransform` initializer, then builds one `Lambda` from `func` and stores it as attribute `lambd`.
- `func` is one callable applied to every key, never split per key, even when iterable (e.g. `torch.nn.Sequential`).
- Lists or tuples of callables are rejected by the non-callable check.
- `Lambdad.__call__` takes `data`: shallow-copies it, replaces each key's value with `lambd` applied to it in key order, returns the copy.
- A missing key raises `KeyError`; the input dict is not modified.

## Implementation constraints
- Add `Lambda` at the end of `monai/transforms/utility/array.py`, after `SimulateDelay`.
- Add `Lambdad` in `monai/transforms/utility/dictionary.py` after `ConcatItemsd`, before the alias block, with alias line `LambdaD = LambdaDict = Lambdad`.
- In `dictionary.py`, add `Callable` to the `typing` import and `Lambda` to the `monai.transforms.utility.array` import.
- Do not call `ensure_tuple_rep` on `func` or add a length check, since it treats iterable callables as sequences.
- Use the inherited `MapTransform` keys handling; add no keys validation.
- Utility modules define no `__all__`; add no export lines.
- Black and flake8 line length: 120.

## Documentation
- `Lambda` docstring: summary `Apply a user-defined lambda as a transform.`; Args entry `func: Lambda/function to be applied.`
- `Lambda` example: ones ndarray of shape (10, 2, 2); `func` keeps the first 4 along axis 0; printed shape (4, 2, 2).
- `Lambdad` docstring: summary `Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`.`; `keys` Args text as in neighbors; `func` as in `Lambda`.
- `Lambdad` example: dict with `image` and `label` ones arrays of shape (10, 2, 2); applies to `label`; prints label shape (4, 2, 2).
- `docs/source/transforms.rst`: add `Lambda` autoclass in Vanilla Transforms after `SimulateDelay`, and `Lambdad` autoclass in Dictionary-based Transforms after `ConcatItemsd`; match neighbor format.

## Test requirements
- `tests/test_lambda.py`: class `TestLambda` subclassing `NumpyImageTestCase2D` from `tests.utils`; use `self.imt`.
- `test_lambda_identity`: identity function; `np.allclose` against calling the function directly.
- `test_lambda_slicing`: slice `[:, :, :6, ::-2]`; `np.allclose` against calling the function directly.
- `tests/test_lambdad.py`: class `TestLambdad` subclassing `NumpyImageTestCase2D`; data dict with key `img` set to `self.imt`.
- `test_lambdad_identity` and `test_lambdad_slicing`: same two functions; keys from `data.keys()`; compare the `img` item.
- Use the license header and `unittest.main()` guard of `tests/test_identity.py`.
- Use numpy arrays only; test no list inputs.
