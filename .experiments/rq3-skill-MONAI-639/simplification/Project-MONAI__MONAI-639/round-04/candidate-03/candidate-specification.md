## Goals
Add vanilla `Lambda` and dictionary-based `Lambdad` transforms. Each applies one user-supplied callable to a value, or to the values under given keys.

## Module architecture
- `monai/transforms/utility/array.py`: add class `Lambda` at the end, after `SimulateDelay`. No new imports are needed.
- `monai/transforms/utility/dictionary.py`:
  - Add `Callable` to the typing import, beside `Optional`.
  - Add `Lambda` to the array import list, after `Identity`.
  - Add class `Lambdad` after `ConcatItemsd`, before the alias block.
  - Append aliases `LambdaD` and `LambdaDict` for `Lambdad` as the last alias line.
- `monai/transforms/__init__.py`: no edit.

## Implementation constraints
- `Lambdad` wraps a `Lambda` built from `func`; it must not reimplement the call.
- Pass `func` directly: no sequence helpers, per-key lists, or extra validation.
- Annotate `func` as `Callable` in both constructors and `keys` as `KeysCollection` in `Lambdad`. Constructors return `None`; `__call__` stays unannotated, as in sibling classes.
- Change no existing code, tests, or dependencies.

## API contracts
- `Lambda`: subclass of `Transform`. The constructor takes a required parameter `func`, with no default, stored as attribute `func`. If `func` is not callable, raise `AssertionError` via an assert statement with message exactly `func must be callable`. No arity checks; never raise `TypeError`.
- `Lambda.__call__(img)`: returns `func(img)` unconverted.
- `Lambdad`: subclass of `MapTransform`. The constructor takes `keys`, passed to the base constructor, and one callable `func`; lists or tuples of callables are unsupported. It builds a `Lambda` from `func` at construction, storing it as attribute `lambd`.
- `Lambdad.__call__(data)`: returns a new dict copy of `data` in which each value whose key is in `keys` is replaced by `lambd` applied to it.

## Documentation
- `Lambda` docstring: summary and a NumPy-only example where `func` keeps the first 4 entries of an all-ones (10, 2, 2) array along axis 0, printing shape (4, 2, 2). Args: `func`, "Lambda/function to be applied."
- `Lambdad` docstring: summary and example applying a slice to `label` in a dict holding `image` and `label`, printing shape (4, 2, 2). Args: `keys` (see also `MapTransform`) and `func`.
- `docs/source/transforms.rst`: insert `Lambda` under "Vanilla Transforms" after `SimulateDelay`, and `Lambdad` under "Dictionary-based Transforms" after `ConcatItemsd`, matching neighbors' `autoclass` and `:special-members: __call__` format.
- Add no CHANGELOG entry.

## Test requirements
- New `tests/test_lambda.py`: `TestLambda` subclasses `NumpyImageTestCase2D` from `tests.utils`, imports `Lambda` from `monai.transforms.utility.array`, uses `self.imt` as input.
  - `test_lambda_identity`: identity function; output matches direct output under `np.allclose`.
  - `test_lambda_slicing`: function returning `x[:, :, :6, ::-2]`; same comparison.
- New `tests/test_lambdad.py`: `TestLambdad` subclasses `NumpyImageTestCase2D` and imports `Lambdad` from `monai.transforms.utility.dictionary`.
  - `test_lambdad_identity`: dict holding `self.imt` under `img`, `keys` set to its keys, identity function; `img` matches direct output under `np.allclose`.
  - `test_lambdad_slicing`: same setup with the slicing function.

## Behavioral acceptance criteria
- A callable that is also iterable, such as `torch.nn.Sequential`, passed to `Lambdad` is applied whole to each listed value, never split per child.
- After `Lambdad` runs, the input dict's values and values under unlisted keys are unchanged.
- `LambdaD` and `LambdaDict` resolve to the `Lambdad` class from `monai.transforms`.
