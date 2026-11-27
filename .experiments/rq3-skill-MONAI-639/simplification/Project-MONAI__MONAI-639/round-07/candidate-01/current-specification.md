## Module architecture
- `monai/transforms/utility/array.py`: add `Lambda` after `SimulateDelay`, at the end of the file.
- `monai/transforms/utility/dictionary.py`: import `Callable` from typing and `Lambda` after `Identity`; add `Lambdad` after `ConcatItemsd`; append aliases `LambdaD` and `LambdaDict` for `Lambdad`.

## Implementation constraints
- `Lambdad` wraps a `Lambda` from `func` and never reimplements the call. Pass `func` directly, adding no helpers or validation.
- Annotate `func` as `Callable` in both constructors and `keys` as `KeysCollection` in `Lambdad`. Constructors return `None`; `__call__` methods stay unannotated.
- Change no existing behavior, tests, or dependencies.

## API contracts
- `Lambda`: subclass of `Transform`. The constructor takes one required parameter, stored as `func`. If `func` is not callable, raise `AssertionError` via an assert statement with message exactly `func must be callable`. Perform no arity checks; never raise `TypeError`.
- `Lambda.__call__(img)`: returns `func(img)` unconverted.
- `Lambdad`: subclass of `MapTransform`. The constructor takes `keys`, passed to the base constructor, and one callable `func`; lists or tuples of callables are unsupported. It builds `lambd` from `func` at construction, so invalid `func` fails immediately.
- `Lambdad.__call__(data)`: returns a copy of `data` with values under `keys` replaced by `lambd` applied to them; the input is unchanged.

## Documentation
- `Lambda` docstring: a summary and a NumPy-only example keeping the first 4 entries of an all-ones (10, 2, 2) array along axis 0, printing shape (4, 2, 2). Args: `func`, "Lambda/function to be applied."
- `Lambdad` docstring: a summary and an example slicing `label` in a dict with `image` and `label`, printing shape (4, 2, 2). Args: `keys` and `func`.
- `docs/source/transforms.rst`: insert `Lambda` after `SimulateDelay` under "Vanilla Transforms" and `Lambdad` after `ConcatItemsd` under "Dictionary-based Transforms", using the neighboring entry format.
- Add no CHANGELOG entry.

## Test requirements
- `tests/test_lambda.py`: `TestLambda` subclasses `NumpyImageTestCase2D` from `tests.utils`, imports `Lambda`, uses `self.imt`. `test_lambda_identity` and `test_lambda_slicing` compare identity and `x[:, :, :6, ::-2]` results with direct output via `np.allclose`.
- `tests/test_lambdad.py`: `TestLambdad` subclasses `NumpyImageTestCase2D`, imports `Lambdad`. `test_lambdad_identity` and `test_lambdad_slicing` set `img` to `self.imt` and `keys` to its keys, then compare `img` with direct output via `np.allclose`.

## Behavioral acceptance criteria
- A callable such as `torch.nn.Sequential` is applied whole to each listed value, never per child.
- `LambdaD` and `LambdaDict` resolve to the `Lambdad` class from `monai.transforms`.
