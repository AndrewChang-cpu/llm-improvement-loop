Lambda and Lambdad transforms

## API contracts
- `Lambda`: subclass of `Transform`; required parameter `func`, annotated `Callable`, not `Optional`, no default.
- `Lambda` stores `func` unchanged as attribute `func`; non-callable `func` raises `AssertionError` with message `func must be callable`.
- `Lambda.__call__` takes `img`, returns `func(img)` with no other processing or copy.
- `Lambdad`: subclass of `MapTransform`; required parameters `keys: KeysCollection`, then `func: Callable` with no default.
- `Lambdad` passes `keys` to the `MapTransform` initializer and stores one `Lambda` built from `func` as attribute `lambd`.
- `func` is one callable applied to every key, never split per key, even if iterable (e.g. `torch.nn.Sequential`).
- Lists or tuples of callables are rejected; the `AssertionError` from `Lambda` propagates.
- `Lambdad.__call__` takes `data`, shallow-copies it, replaces each value with `lambd` applied to it in key order, returns the copy.
- A missing key raises `KeyError`; the input dict is not modified.

## Implementation constraints
- Import `Callable` from `typing` and `Lambda` from `monai.transforms.utility.array` into `dictionary.py`.
- Do not call `ensure_tuple_rep` or check `func` length; iterable callables would be treated as sequences.
- Rely on inherited `MapTransform` keys handling; add no keys validation.
- Black and flake8 line length: 120.

## Module architecture
- `monai/transforms/utility/array.py`: append `Lambda` after `SimulateDelay`.
- `monai/transforms/utility/dictionary.py`: add `Lambdad` after `ConcatItemsd`, before the alias block; add alias `LambdaD = LambdaDict = Lambdad` after the `ConcatItemsd` alias.
- Add no `__all__` or export lines.

## Documentation
- `Lambda` docstring: summary `Apply a user-defined lambda as a transform.`; Args entry `func: Lambda/function to be applied.`
- `Lambda` example: ones array of shape (10, 2, 2); `func` keeps the first 4 along axis 0; printed shape (4, 2, 2).
- `Lambdad` docstring: summary `Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`.`; Args as in neighbors.
- `Lambdad` example: `image` and `label` ones arrays of shape (10, 2, 2); key `label`; printed shape (4, 2, 2).
- `docs/source/transforms.rst`: `Lambda` entry after `SimulateDelay`; `Lambdad` entry after `ConcatItemsd`.

## Test requirements
- `tests/test_lambda.py`: `TestLambda` subclasses `NumpyImageTestCase2D` from `tests.utils`, uses `self.imt`; `test_lambda_identity` and `test_lambda_slicing` (`[:, :, :6, ::-2]`) compare with `np.allclose` against a direct call.
- `tests/test_lambdad.py`: `TestLambdad` subclasses `NumpyImageTestCase2D`, data dict key `img` set to `self.imt`; `test_lambdad_identity` and `test_lambdad_slicing` use the same functions and compare the `img` item.
- Copy the license header and `unittest.main()` guard from `tests/test_identity.py`.
- Pass numpy arrays only; no list inputs or list-of-callables tests.
