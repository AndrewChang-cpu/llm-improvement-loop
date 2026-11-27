## Module architecture
- `monai/transforms/utility/array.py`: add `Lambda` after `SimulateDelay`, at file end.
- `monai/transforms/utility/dictionary.py`: import `Callable` from typing and `Lambda`; add `Lambdad` after `ConcatItemsd`, then aliases `LambdaD` and `LambdaDict` for `Lambdad`.

## Implementation constraints
- `Lambdad` never reimplements the call; add no helpers or validation.
- Annotate `func` as `Callable` and `Lambdad`'s `keys` as `KeysCollection`; constructors return `None`; leave `__call__` unannotated.
- Change no existing behavior, tests, or dependencies; add no CHANGELOG entry.

## API contracts
- `Lambda`: subclass of `Transform`. Constructor takes one required parameter, `func`. If `func` is not callable, an assert statement raises `AssertionError` with message exactly `func must be callable`. Perform no arity checks; never raise `TypeError`. `__call__(img)` returns `func(img)` unchanged.
- `Lambdad`: subclass of `MapTransform`. The constructor takes `keys` (passed to the base constructor) and one callable `func`, wrapped in a `Lambda` at construction; lists or tuples of callables are unsupported. `__call__(data)` returns a copy of `data` with values under `keys` replaced by `lambd` applied to them; the input is unchanged.

## Documentation
- `Lambda` docstring: summary; NumPy-only example keeping the first 4 entries of an all-ones (10, 2, 2) array along axis 0, printing shape (4, 2, 2); Args `func`: "Lambda/function to be applied."
- `Lambdad` docstring: summary; example slicing `label` in a dict holding `image` and `label`, printing shape (4, 2, 2); Args `keys` and `func`.
- `docs/source/transforms.rst`: add `Lambda` after `SimulateDelay` under "Vanilla Transforms" and `Lambdad` after `ConcatItemsd` under "Dictionary-based Transforms", matching neighboring entries.

## Test requirements
- `tests/test_lambda.py`: `TestLambda` subclasses `NumpyImageTestCase2D` from `tests.utils`, imports `Lambda`, and uses `self.imt`. `test_lambda_identity` and `test_lambda_slicing` compare identity and `x[:, :, :6, ::-2]` results with direct output via `np.allclose`.
- `tests/test_lambdad.py`: `TestLambdad` subclasses `NumpyImageTestCase2D` and imports `Lambdad`. `test_lambdad_identity` and `test_lambdad_slicing` set `img` to `self.imt` and `keys` to its keys, then compare `img` with direct output via `np.allclose`.

## Behavioral acceptance criteria
- A callable such as `torch.nn.Sequential` is applied whole to each listed value, never per child.
- `LambdaD` and `LambdaDict` resolve to `Lambdad` in `monai.transforms`.
