## Goals
Add `Lambda` and `Lambdad` transforms applying a user-supplied callable to a value or to values under given keys.

## Module architecture
- `monai/transforms/utility/array.py`: add class `Lambda` at the end, after `SimulateDelay`.
- `monai/transforms/utility/dictionary.py`:
  - Import `Callable` from typing.
  - Import `Lambda` from the array module after `Identity`.
  - Add class `Lambdad` after `ConcatItemsd`, before the aliases.
  - Append aliases `LambdaD` and `LambdaDict` pointing to `Lambdad`.

## Implementation constraints
- `Lambdad` wraps a `Lambda` built from `func` and never reimplements the call. Pass `func` directly, with no sequence helpers, per-key function lists, or extra validation.
- Annotate `func` as `Callable` in both constructors and `keys` as `KeysCollection` in `Lambdad`. Constructors return `None`; `__call__` methods stay unannotated.
- Change no existing behavior. Add no dependencies.

## API contracts
- `Lambda`: subclass of `Transform`. The constructor takes one required parameter `func`, stored as `func`. If `func` is not callable, raise `AssertionError` through an assert statement with message exactly `func must be callable`. Perform no arity checks; never raise `TypeError`.
- `Lambda.__call__(img)`: returns `func(img)` unconverted.
- `Lambdad`: subclass of `MapTransform`. The constructor takes `keys`, passed to the base constructor, and one callable `func`; lists or tuples of callables are unsupported. It builds `lambd`, a `Lambda` from `func`, at construction, so invalid `func` fails immediately.
- `Lambdad.__call__(data)`: returns a copy of `data` with values under `keys` replaced by `lambd` applied to them. Other entries and the input dict are unchanged.

## Documentation
- `Lambda` docstring: a summary and a NumPy-only example keeping the first 4 entries of an all-ones (10, 2, 2) array along axis 0, printing shape (4, 2, 2). Args: `func`, "Lambda/function to be applied."
- `Lambdad` docstring: a summary and an example slicing `label` in a dict with `image` and `label`, printing shape (4, 2, 2). Args: `keys` (see also `MapTransform`) and `func`.
- `docs/source/transforms.rst`: insert `Lambda` under "Vanilla Transforms" after `SimulateDelay`, and `Lambdad` under "Dictionary-based Transforms" after `ConcatItemsd`, matching neighbors (`autoclass`, `:members:`, `:special-members: __call__`).
- Add no CHANGELOG entry.

## Test requirements
- New `tests/test_lambda.py`: `TestLambda` subclasses `NumpyImageTestCase2D` from `tests.utils`, imports `Lambda` from `monai.transforms.utility.array`, and uses `self.imt`.
  - `test_lambda_identity` and `test_lambda_slicing`: identity and `x[:, :, :6, ::-2]` functions match the direct output under `np.allclose`.
- New `tests/test_lambdad.py`: `TestLambdad` subclasses `NumpyImageTestCase2D`, imports `Lambdad` from `monai.transforms.utility.dictionary`.
  - `test_lambdad_identity` and `test_lambdad_slicing`: with `img` set to `self.imt` and `keys` set to its keys, `img` matches the direct output under `np.allclose`.
- Do not edit existing tests.

## Behavioral acceptance criteria
- A callable such as `torch.nn.Sequential` passed to `Lambdad` is applied whole to each listed value, never per child.
- `LambdaD` and `LambdaDict` resolve to the `Lambdad` class from `monai.transforms`.
