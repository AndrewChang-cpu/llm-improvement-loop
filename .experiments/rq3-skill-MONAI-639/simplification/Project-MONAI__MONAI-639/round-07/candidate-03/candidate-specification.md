## Module architecture
- `monai/transforms/utility/array.py`: add `Lambda` at the end of the file.
- `monai/transforms/utility/dictionary.py`: import `Callable` from typing and `Lambda` after `Identity`; add `Lambdad` after `ConcatItemsd`; append aliases `LambdaD` and `LambdaDict` for `Lambdad`.

## Implementation constraints
- `Lambdad` wraps a `Lambda` built from `func`, adding no helpers or validation.
- Annotate `func` as `Callable` in both constructors; annotate `keys` as `KeysCollection` in `Lambdad`. Constructors return `None`; `__call__` methods stay unannotated.
- Change no existing behavior, tests, dependencies, or CHANGELOG.

## API contracts
- `Lambda`: subclass of `Transform`. The constructor takes one required parameter, `func`. If `func` is not callable, an assert statement raises `AssertionError` with message exactly `func must be callable`. No arity checks; never raise `TypeError`.
- `Lambda.__call__(img)`: returns `func(img)` unconverted.
- `Lambdad`: subclass of `MapTransform`. The constructor takes `keys`, passed to the base constructor, and one callable `func`; lists or tuples of callables are unsupported. It builds `lambd` from `func` at construction.
- `Lambdad.__call__(data)`: returns a copy of `data` with `keys` values replaced by `lambd` applied; the input is unchanged.

## Documentation
- `Lambda` docstring: a summary and a NumPy-only example of the first 4 entries along axis 0 of an all-ones (10, 2, 2) array, printing shape (4, 2, 2). Args: `func`, "Lambda/function to be applied."
- `Lambdad` docstring: a summary and a dict example slicing `label` alongside `image`, printing shape (4, 2, 2). Args: `keys` and `func`.
- `docs/source/transforms.rst`: insert `Lambda` after `SimulateDelay` under "Vanilla Transforms" and `Lambdad` after `ConcatItemsd` under "Dictionary-based Transforms", matching neighbors.

## Test requirements
- `tests/test_lambda.py`: `TestLambda` subclasses `NumpyImageTestCase2D` from `tests.utils` and uses `self.imt`. `test_lambda_identity` and `test_lambda_slicing` compare `x[:, :, :6, ::-2]` results with direct output via `np.allclose`.
- `tests/test_lambdad.py`: `TestLambdad` subclasses `NumpyImageTestCase2D`. `test_lambdad_identity` and `test_lambdad_slicing` use `self.imt` and its keys, then compare with direct output via `np.allclose`.

## Behavioral acceptance criteria
- A callable such as `torch.nn.Sequential` is applied whole to each listed value, never per child.
- `LambdaD` and `LambdaDict` resolve to `Lambdad` from `monai.transforms`.
