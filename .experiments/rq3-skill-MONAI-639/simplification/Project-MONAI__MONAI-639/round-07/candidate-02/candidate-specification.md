## Module architecture
- `monai/transforms/utility/array.py`: append `Lambda` after `SimulateDelay`.
- `monai/transforms/utility/dictionary.py`: import `Callable` from typing and `Lambda` after `Identity`. Add `Lambdad` after `ConcatItemsd`, plus aliases `LambdaD` and `LambdaDict`.

## Implementation constraints
- `Lambdad` wraps a `Lambda` from `func` and never reimplements the call. Pass `func` directly, adding no helpers or validation.
- Annotate `func` as `Callable` in both constructors and `keys` as `KeysCollection` in `Lambdad`. Constructors return `None`; `__call__` methods stay unannotated.
- Change no existing behavior, tests, or dependencies.

## API contracts
- `Lambda`: subclass of `Transform`. One required parameter, stored as `func`. If `func` is not callable, an assert raises `AssertionError` with message exactly `func must be callable`. Perform no arity checks and never raise `TypeError`.
- `Lambda.__call__(img)`: returns `func(img)` unconverted.
- `Lambdad`: subclass of `MapTransform`. The constructor takes `keys`, passed to the base, and a callable `func`; lists or tuples are unsupported. It builds `lambd` from `func` at construction, so invalid input fails immediately.
- `Lambdad.__call__(data)`: returns a copy of `data` with `lambd` applied under `keys`; the input is unchanged.

## Documentation
- `Lambda` docstring: a summary and a NumPy-only example keeping the first 4 entries of a (10, 2, 2) ones array along axis 0, printing shape (4, 2, 2). Args: `func`.
- `Lambdad` docstring: a summary and a dict example slicing `label`, printing shape (4, 2, 2). Args: `keys` and `func`.
- `docs/source/transforms.rst`: insert `Lambda` after `SimulateDelay` under "Vanilla Transforms" and `Lambdad` after `ConcatItemsd` under "Dictionary-based Transforms", matching neighbors.

## Test requirements
- `tests/test_lambda.py`: `TestLambda` subclasses `NumpyImageTestCase2D` from `tests.utils` and uses `self.imt`. `test_lambda_identity` and `test_lambda_slicing` compare identity and `x[:, :, :6, ::-2]` results to direct output with `np.allclose`.
- `tests/test_lambdad.py`: `TestLambdad` subclasses `NumpyImageTestCase2D` and imports `Lambdad`. `test_lambdad_identity` and `test_lambdad_slicing` set `img` and `keys` from `self.imt`, then compare `img` with direct output via `np.allclose`.

## Behavioral acceptance criteria
- A callable such as `torch.nn.Sequential` is applied whole to each listed value, never per child.
- `LambdaD` and `LambdaDict` resolve to the `Lambdad` class from `monai.transforms`.
