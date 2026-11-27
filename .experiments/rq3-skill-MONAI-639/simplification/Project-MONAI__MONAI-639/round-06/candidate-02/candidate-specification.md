## Goals
Add `Lambda` and `Lambdad`, applying a user-supplied callable to a value or to values under given keys.

## Module architecture
- `monai/transforms/utility/array.py`: add `Lambda` at the end, after `SimulateDelay`.
- `monai/transforms/utility/dictionary.py`: import `Callable` from typing and `Lambda` after `Identity`; add `Lambdad` after `ConcatItemsd`; append aliases `LambdaD` and `LambdaDict` pointing to `Lambdad`.

## Implementation constraints
- `Lambdad` wraps a `Lambda` built from `func`, adding no sequence helpers, per-key lists, or validation.
- Annotate `func` as `Callable` in both constructors and `keys` as `KeysCollection` in `Lambdad`. Constructors return `None`; `__call__` methods stay unannotated.
- Change no existing behavior. Add no dependencies or CHANGELOG entry.

## API contracts
- `Lambda` subclasses `Transform`. The constructor takes required `func`, stored as `func`. If `func` is not callable, an assert statement raises `AssertionError` with message exactly `func must be callable`. Perform no arity checks; never raise `TypeError`.
- `Lambda.__call__(img)` returns `func(img)` unconverted.
- `Lambdad` subclasses `MapTransform`. The constructor takes `keys`, passed to the base constructor, and one callable `func`; lists or tuples of callables are unsupported. It builds `lambd`, a `Lambda` from `func`, so invalid `func` fails immediately.
- `Lambdad.__call__(data)` returns a copy of `data` with values under `keys` replaced by `lambd` applied to them. The input dict is unchanged.

## Documentation
- `Lambda` docstring: summary and NumPy-only example keeping the first 4 entries of an all-ones (10, 2, 2) array along axis 0, printing shape (4, 2, 2). Args: `func`.
- `Lambdad` docstring: summary and example slicing `label` in a dict with `image` and `label`, printing shape (4, 2, 2). Args: `keys` (see `MapTransform`) and `func`.
- `docs/source/transforms.rst`: insert `Lambda` after `SimulateDelay` under "Vanilla Transforms" and `Lambdad` after `ConcatItemsd` under "Dictionary-based Transforms", using neighbors' directives (`autoclass`, `:members:`, `:special-members: __call__`).

## Test requirements
- New `tests/test_lambda.py`: `TestLambda` subclasses `NumpyImageTestCase2D` from `tests.utils`, imports `Lambda` from `monai.transforms.utility.array`, and uses `self.imt`. `test_lambda_identity` and `test_lambda_slicing` (identity and `x[:, :, :6, ::-2]`) must match direct output under `np.allclose`.
- New `tests/test_lambdad.py`: `TestLambdad` subclasses `NumpyImageTestCase2D`, imports `Lambdad` from `monai.transforms.utility.dictionary`. `test_lambdad_identity` and `test_lambdad_slicing` set `img` to `self.imt` and `keys` to its keys; `img` must match direct output under `np.allclose`.
- Do not edit existing tests.

## Behavioral acceptance criteria
- `torch.nn.Sequential` passed to `Lambdad` is applied whole to each listed value, never per child.
- `LambdaD` and `LambdaDict` resolve to the `Lambdad` class from `monai.transforms`.
