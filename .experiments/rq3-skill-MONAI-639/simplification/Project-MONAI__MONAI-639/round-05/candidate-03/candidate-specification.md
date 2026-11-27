## Goals
Add `Lambda` and `Lambdad` transforms applying a user callable to a value or to values under given keys.

## Module architecture
- `monai/transforms/utility/array.py`: add class `Lambda` after `SimulateDelay`. `Callable` is already imported.
- `monai/transforms/utility/dictionary.py`: add `Callable` to the typing import; add `Lambda` to the array import list after `Identity`; add class `Lambdad` after `ConcatItemsd`, before the aliases; add aliases `LambdaD` and `LambdaDict` for `Lambdad`.
- `monai/transforms/__init__.py`: no edit.

## Implementation constraints
- `Lambdad` wraps a `Lambda` built from `func`; it must not reimplement the call.
- Do not add sequence helpers, per-key function lists, or extra validation.
- Annotate `func` as `Callable` in both constructors and `keys` as `KeysCollection` in `Lambdad`. Constructors return `None`; `__call__` stays unannotated.
- Change no existing behavior; add no dependencies.

## API contracts
- `Lambda`: subclass of `Transform`. The constructor takes one parameter `func`, stores it as attribute `func`, and, if `func` is not callable, raises `AssertionError` via an assert statement with message exactly `func must be callable`. Perform no arity checks and never raise `TypeError`.
- `Lambda.__call__(img)`: returns `func(img)` unconverted.
- `Lambdad`: subclass of `MapTransform`. The constructor takes `keys`, passed to the base constructor, and one callable `func`; lists or tuples are unsupported. It immediately builds a `Lambda` from `func`, so invalid `func` fails at construction, and stores it as `lambd`.
- `Lambdad.__call__(data)`: returns a copy of `data` with values under `keys` replaced by `lambd` applied to them; other entries and the input dict are unchanged.

## Documentation
- `Lambda` docstring: summary, NumPy-only example keeping the first 4 entries of an all-ones (10, 2, 2) array along axis 0 and printing shape (4, 2, 2); Args `func`: "Lambda/function to be applied."
- `Lambdad` docstring: summary and example applying a slice to `label` in a dict holding `image` and `label`, printing shape (4, 2, 2); Args: `keys` ("See also" `MapTransform`) and `func`.
- `docs/source/transforms.rst`: insert `Lambda` under "Vanilla Transforms" after `SimulateDelay`, and `Lambdad` under "Dictionary-based Transforms" after `ConcatItemsd`. Match neighbors: `autoclass`, `:members:`, `:special-members: __call__`.
- Add no CHANGELOG entry.

## Test requirements
- Create `tests/test_lambda.py`: `TestLambda` subclasses `NumpyImageTestCase2D` from `tests.utils`, imports `Lambda` from `monai.transforms.utility.array`, and uses `self.imt`. `test_lambda_identity` and `test_lambda_slicing` (function returns `x[:, :, :6, ::-2]`) compare transform output with direct function output under `np.allclose`.
- Create `tests/test_lambdad.py`: `TestLambdad` subclasses `NumpyImageTestCase2D` and imports `Lambdad` from `monai.transforms.utility.dictionary`. `test_lambdad_identity` and `test_lambdad_slicing` use identity or slicing functions on a dict with `img` set to `self.imt` and `keys` set to its keys; `img` matches direct function output under `np.allclose`.
- Do not edit or delete existing tests.

## Behavioral acceptance criteria
- Iterable callables such as `torch.nn.Sequential` passed to `Lambdad` are applied whole to each listed value, never split per child.
- `LambdaD` and `LambdaDict` resolve to the `Lambdad` class from `monai.transforms`.
