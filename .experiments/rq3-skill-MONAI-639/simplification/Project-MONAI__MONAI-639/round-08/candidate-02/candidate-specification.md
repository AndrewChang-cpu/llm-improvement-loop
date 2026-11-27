## Module architecture
- `monai/transforms/utility/array.py`: append `Lambda` to the file.
- `monai/transforms/utility/dictionary.py`: import `Callable` and `Lambda` (after `Identity`); add `Lambdad` after `ConcatItemsd`, plus aliases `LambdaD` and `LambdaDict`.

## Implementation constraints
- `Lambdad` wraps a `Lambda` built from `func`; add no helpers or validation.
- Annotate `func` as `Callable` in both constructors and `keys` as `KeysCollection` in `Lambdad`. Constructors return `None`; `__call__` unannotated.
- Change nothing else, including tests or CHANGELOG.

## API contracts
- `Lambda`: subclass of `Transform`; one required constructor parameter, `func`. If `func` is not callable, an assert statement raises `AssertionError` with message exactly `func must be callable`. No arity checks; never raise `TypeError`.
- `Lambda.__call__(img)`: returns `func(img)` unconverted.
- `Lambdad`: subclass of `MapTransform`; constructor takes `keys` (passed to the base) and one callable `func`, wrapped into `lambd` at construction. Lists or tuples of callables are unsupported.
- `Lambdad.__call__(data)`: returns a copy of `data` with `keys` values replaced by `lambd` applied; input is unchanged.

## Documentation
- `Lambda` docstring: summary and NumPy-only example slicing the first 4 entries along axis 0 of an all-ones (10, 2, 2) array, printing shape (4, 2, 2). Args: `func`.
- `Lambdad` docstring: summary and dict example slicing `label` alongside `image`, printing shape (4, 2, 2). Args: `keys`, `func`.
- `docs/source/transforms.rst`: insert `Lambda` after `SimulateDelay` (Vanilla Transforms) and `Lambdad` after `ConcatItemsd` (Dictionary-based Transforms).

## Test requirements
- `tests/test_lambda.py`: `TestLambda` subclasses `NumpyImageTestCase2D` from `tests.utils`, uses `self.imt`; `test_lambda_identity` and `test_lambda_slicing` compare `x[:, :, :6, ::-2]` with direct output via `np.allclose`.
- `tests/test_lambdad.py`: `TestLambdad` subclasses `NumpyImageTestCase2D`. `test_lambdad_identity` and `test_lambdad_slicing` use `self.imt`, then compare with direct output via `np.allclose`.

## Behavioral acceptance criteria
- A callable such as `torch.nn.Sequential` is applied whole to each listed value, never per child.
- `LambdaD` and `LambdaDict` resolve to `Lambdad` from `monai.transforms`.
