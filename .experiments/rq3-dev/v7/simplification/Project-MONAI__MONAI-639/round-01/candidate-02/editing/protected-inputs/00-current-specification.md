Lambda and Lambdad transforms

## API contracts
- `Lambda`: subclass of `Transform`; constructor parameter `func`, annotated `Callable`, required, not `Optional`, no default.
- `Lambda` constructor: stores `func` unchanged as attribute `func`; a non-callable `func` raises `AssertionError` with message `func must be callable`.
- `Lambda.__call__` takes `img` and returns `func` applied to `img`; no other processing, no copy.
- `Lambdad`: subclass of `MapTransform`; constructor parameters `keys: KeysCollection`, then `func: Callable`, both required, no default for `func`.
- `Lambdad` constructor: passes `keys` to the inherited `MapTransform` initializer, then builds one `Lambda` from `func` and stores it as attribute `lambd`.
- `func` is one callable applied to every key; never split per key, even when the callable is also iterable (e.g. `torch.nn.Sequential`).
- Lists or tuples of callables are not accepted; a non-callable `func` raises `AssertionError` through `Lambda`.
- `Lambdad.__call__` takes `data`: shallow-copies it, replaces each key's value with `lambd` applied to it in key order, returns the copy.
- A missing key raises `KeyError`; the input dict is not modified.

## Implementation constraints
- Add `Lambda` at the end of `monai/transforms/utility/array.py`, after `SimulateDelay`.
- Add `Lambdad` in `monai/transforms/utility/dictionary.py` after `ConcatItemsd`, before the alias block.
- In `dictionary.py`, add `Callable` to the existing `typing` import and `Lambda` to the existing `monai.transforms.utility.array` import list.
- Do not call `ensure_tuple_rep` on `func`, and add no length check; `ensure_tuple_rep` treats any iterable callable as a sequence.
- Use the inherited `MapTransform` keys handling; write no keys validation.
- Black and flake8 line length: 120.

## Module architecture
- `monai/transforms/utility/array.py`: `Lambda` class.
- `monai/transforms/utility/dictionary.py`: `Lambdad` class, and alias line `LambdaD = LambdaDict = Lambdad` after `ConcatItemsD = ConcatItemsDict = ConcatItemsd`.
- Utility modules define no `__all__`; star imports export both names, so add no export lines.

## Documentation
- `Lambda` docstring: summary `Apply a user-defined lambda as a transform.`; Args entry `func: Lambda/function to be applied.`
- `Lambda` example: ndarray of ones, shape (10, 2, 2); `func` keeps the first 4 along axis 0; printed shape (4, 2, 2). No list-input examples.
- `Lambdad` docstring: summary `Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`.`; `keys` Args text as in neighbors; `func` as in `Lambda`.
- `Lambdad` example: dict with `image` and `label` ndarrays of shape (10, 2, 2); key `label`; printed label shape (4, 2, 2).
- `docs/source/transforms.rst`: `Lambda` autoclass entry in Vanilla Transforms after `SimulateDelay`, before `SplitChannel`.
- `docs/source/transforms.rst`: `Lambdad` autoclass entry in Dictionary-based Transforms after `ConcatItemsd`, before Transform Adaptors.
- Both entries use the same format as their neighbors.

## Test requirements
- `tests/test_lambda.py`: class `TestLambda` subclassing `NumpyImageTestCase2D` from `tests.utils`; use `self.imt`.
- `test_lambda_identity`: identity function; `np.allclose` against calling the function directly.
- `test_lambda_slicing`: slice `[:, :, :6, ::-2]`; `np.allclose` against calling the function directly.
- `tests/test_lambdad.py`: class `TestLambdad` subclassing `NumpyImageTestCase2D`; data dict with key `img` set to `self.imt`.
- `test_lambdad_identity` and `test_lambdad_slicing`: same two functions; keys from `data.keys()`; compare the `img` item.
- Use the license header and `unittest.main()` guard of `tests/test_identity.py`.
- Pass numpy arrays only; no list inputs; do not test list-of-callables or list repetition.
