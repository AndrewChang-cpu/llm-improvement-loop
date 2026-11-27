## Module architecture
- `monai/transforms/utility/array.py`: add `Lambda` at file end.
- `monai/transforms/utility/dictionary.py`: import `Callable` and `Lambda` (after `Identity`); add `Lambdad` after `ConcatItemsd`; append aliases `LambdaD` and `LambdaDict`.

## Implementation constraints
- `Lambdad` wraps a `Lambda` built from `func`; no helpers or validation.
- Annotate `func` as `Callable` in both constructors and `keys` as `KeysCollection` in `Lambdad`. Constructors return `None`; `__call__` stays unannotated.
- Change nothing existing: behavior, tests, dependencies, CHANGELOG.

## API contracts
- `Lambda`: subclass of `Transform`; constructor takes required `func`. If `func` is not callable, an assert raises `AssertionError` with message exactly `func must be callable`. No arity checks; never raise `TypeError`.
- `Lambda.__call__(img)`: returns `func(img)` unconverted.
- `Lambdad`: subclass of `MapTransform`; constructor takes `keys`, passed to the base, and one callable `func` (lists or tuples unsupported), building `lambd` from `func` at construction.
- `Lambdad.__call__(data)`: returns a copy of `data` with `keys` values replaced by `lambd` applied; input is unchanged.

## Documentation
- `Lambda` docstring: a summary and a NumPy-only example of the first 4 entries along axis 0 of an all-ones (10, 2, 2) array, printing shape (4, 2, 2). Args: `func`.
- `Lambdad` docstring: a summary and a dict example slicing `label` alongside `image`, printing shape (4, 2, 2). Args: `keys` and `func`.
- `docs/source/transforms.rst`: insert `Lambda` after `SimulateDelay` (Vanilla Transforms) and `Lambdad` after `ConcatItemsd` (Dictionary-based Transforms).

## Test requirements
- `tests/test_lambda.py`: `TestLambda` subclasses `NumpyImageTestCase2D`, uses `self.imt`. `test_lambda_identity` and `test_lambda_slicing` compare `x[:, :, :6, ::-2]` results with direct output via `np.allclose`.
- `tests/test_lambdad.py`: `TestLambdad` subclasses `NumpyImageTestCase2D`. `test_lambdad_identity` and `test_lambdad_slicing` compare `self.imt` keys with direct output via `np.allclose`.

## Behavioral acceptance criteria
- A callable such as `torch.nn.Sequential` applies whole to each value, never per child.
- `LambdaD` and `LambdaDict` resolve to `Lambdad` from `monai.transforms`.
