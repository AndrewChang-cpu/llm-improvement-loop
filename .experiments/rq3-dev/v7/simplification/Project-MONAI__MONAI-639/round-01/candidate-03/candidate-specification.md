Lambda and Lambdad transforms

## API contracts
- `Lambda`: subclass of `Transform`; required parameter `func: Callable`, not `Optional`, no default.
- `Lambda` constructor: stores `func` unchanged as attribute `func`; non-callable `func` raises `AssertionError` with message `func must be callable`.
- `Lambda.__call__(img)`: returns `func` applied to `img`; no other processing, no copy.
- `Lambdad`: subclass of `MapTransform`; required parameters `keys: KeysCollection`, then `func: Callable`, no default for `func`.
- `Lambdad` constructor: passes `keys` to `MapTransform`, then stores one `Lambda` built from `func` as attribute `lambd`.
- `func` is one callable applied to every key, never split per key, even when iterable (e.g. `torch.nn.Sequential`). Lists or tuples of callables are rejected.
- `Lambdad.__call__(data)`: shallow-copies `data`, applies `lambd` to each key's value in key order, returns the copy.
- A missing key raises `KeyError`; the input dict is not modified.

## Implementation constraints
- Add `Lambda` at the end of `monai/transforms/utility/array.py`, after `SimulateDelay`.
- Add `Lambdad` in `monai/transforms/utility/dictionary.py` after `ConcatItemsd`, before the alias block, plus alias line `LambdaD = LambdaDict = Lambdad` after `ConcatItemsD = ConcatItemsDict = ConcatItemsd`.
- In `dictionary.py`, add `Callable` to the existing `typing` import and `Lambda` to the existing `monai.transforms.utility.array` import list.
- Do not call `ensure_tuple_rep` on `func` or add length checks; it would split iterable callables.
- Use the inherited `MapTransform` keys handling; write no keys validation.
- Utility modules define no `__all__`; add no export lines.
- Black and flake8 line length: 120.

## Documentation
- `Lambda` docstring: summary `Apply a user-defined lambda as a transform.`; Args entry `func: Lambda/function to be applied.`
- `Lambda` example: ones ndarray of shape (10, 2, 2); `func` keeps the first 4 along axis 0; printed shape (4, 2, 2).
- `Lambdad` docstring: summary `Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`.`; `keys` Args text as in neighbors; `func` as in `Lambda`.
- `Lambdad` example: dict with `image` and `label` ndarrays of shape (10, 2, 2); key `label`; printed label shape (4, 2, 2).
- `docs/source/transforms.rst`: `Lambda` autoclass entry in Vanilla Transforms after `SimulateDelay`, before `SplitChannel`; `Lambdad` entry in Dictionary-based Transforms after `ConcatItemsd`, before Transform Adaptors. Match neighbor format.

## Test requirements
- `tests/test_lambda.py`: class `TestLambda` subclassing `NumpyImageTestCase2D` from `tests.utils`; use `self.imt`.
- `test_lambda_identity`: identity function, checked with `np.allclose` against a direct call.
- `test_lambda_slicing`: slice `[:, :, :6, ::-2]`, checked the same way.
- `tests/test_lambdad.py`: class `TestLambdad` subclassing `NumpyImageTestCase2D`; data dict with key `img` set to `self.imt`.
- `test_lambdad_identity` and `test_lambdad_slicing`: same two functions; iterate `data.keys()`; compare the `img` item.
- Use the license header and `unittest.main()` guard of `tests/test_identity.py`.
- Use numpy arrays only; do not test list inputs.
