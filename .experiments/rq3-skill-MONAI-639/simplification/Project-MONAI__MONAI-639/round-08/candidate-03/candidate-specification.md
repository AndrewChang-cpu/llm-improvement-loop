## Module architecture
- `monai/transforms/utility/array.py`: append `Lambda`.
- `monai/transforms/utility/dictionary.py`: import `Callable` from typing and `Lambda` after `Identity`; add `Lambdad` after `ConcatItemsd`; alias `LambdaD` and `LambdaDict` to `Lambdad`.

## Implementation constraints
- `Lambdad` wraps a `Lambda` built from `func`, with no helpers or extra validation.
- Annotate `func` as `Callable` in both constructors and `keys` as `KeysCollection` in `Lambdad`. Constructors return `None`; `__call__` stays unannotated.
- Change no existing behavior, tests, dependencies, or CHANGELOG.

## API contracts
- `Lambda`: subclass of `Transform`. Constructor takes required `func`. A non-callable `func` triggers an assert raising `AssertionError` with message exactly `func must be callable`. No arity checks; never raise `TypeError`.
- `Lambda.__call__(img)`: returns `func(img)` unconverted.
- `Lambdad`: subclass of `MapTransform`; constructor passes `keys` to the base, takes one callable `func` (lists or tuples unsupported), and builds `lambd` from it.
- `Lambdad.__call__(data)`: returns a copy of `data` with `keys` values replaced by `lambd` applied; input is unchanged.

## Documentation
- `Lambda` docstring: summary and a NumPy-only example: first 4 entries along axis 0 of an all-ones (10, 2, 2) array, printing shape (4, 2, 2). Args: `func`, "Lambda/function to be applied."
- `Lambdad` docstring: summary and a dict example slicing `label` alongside `image`, printing shape (4, 2, 2). Args: `keys` and `func`.
- `docs/source/transforms.rst`: add `Lambda` after `SimulateDelay` (Vanilla Transforms) and `Lambdad` after `ConcatItemsd` (Dictionary-based Transforms).

## Test requirements
- `tests/test_lambda.py`: `TestLambda` subclasses `NumpyImageTestCase2D` from `tests.utils`, using `self.imt`. `test_lambda_identity` and `test_lambda_slicing` compare `x[:, :, :6, ::-2]` results with direct output via `np.allclose`.
- `tests/test_lambdad.py`: `TestLambdad` subclasses `NumpyImageTestCase2D`. `test_lambdad_identity` and `test_lambdad_slicing` use `self.imt` and its keys, and compare via `np.allclose`.

## Behavioral acceptance criteria
- A callable such as `torch.nn.Sequential` is applied whole to each listed value, never per child.
- `LambdaD` and `LambdaDict` resolve to `Lambdad`.
