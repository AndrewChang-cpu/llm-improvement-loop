## Goals
Add `Lambda` and `Lambdad` transforms applying a callable to a value or to values under given keys.

## Module architecture
- `monai/transforms/utility/array.py`: add `Lambda` at the end, after `SimulateDelay`.
- `monai/transforms/utility/dictionary.py`: import `Callable` and `Lambda` (after `Identity`); add `Lambdad` after `ConcatItemsd`; append aliases `LambdaD` and `LambdaDict`.

## Implementation constraints
- `Lambdad` wraps a `Lambda` built from `func`. Never reimplement the call or add sequence helpers, per-key function lists, or validation.
- Annotate `func` as `Callable` in both constructors and `keys` as `KeysCollection` in `Lambdad`. Constructors return `None`; `__call__` stays unannotated.
- Change no existing behavior. Add no dependencies.

## API contracts
- `Lambda`: subclass of `Transform`. The constructor takes one required parameter `func`, stored as `func`. A non-callable `func` raises `AssertionError` via an assert statement with message exactly `func must be callable`. No arity checks; never raise `TypeError`.
- `Lambda.__call__(img)`: returns `func(img)` unconverted.
- `Lambdad`: subclass of `MapTransform`. The constructor passes `keys` to the base constructor, takes one callable `func` (lists or tuples unsupported), and builds `lambd`, a `Lambda` from `func`, so invalid `func` fails at construction.
- `Lambdad.__call__(data)`: returns a copy of `data` with values under `keys` replaced by `lambd` results; the input dict is unchanged.

## Documentation
- `Lambda` docstring: a summary and a NumPy-only example keeping the first 4 entries of an all-ones (10, 2, 2) array along axis 0, printing shape (4, 2, 2). Args: `func`, "Lambda/function to be applied."
- `Lambdad` docstring: a summary and an example slicing `label` in a dict with `image` and `label`, printing shape (4, 2, 2). Args: `keys` and `func`.
- `docs/source/transforms.rst`: add `Lambda` after `SimulateDelay` under "Vanilla Transforms" and `Lambdad` after `ConcatItemsd` under "Dictionary-based Transforms", copying neighbor directives. Add no CHANGELOG entry.

## Test requirements
- `tests/test_lambda.py` (new): `TestLambda` subclasses `NumpyImageTestCase2D`, imports `Lambda` from `monai.transforms.utility.array`, and uses `self.imt`. `test_lambda_identity` and `test_lambda_slicing` compare identity and `x[:, :, :6, ::-2]` functions with the direct output via `np.allclose`.
- `tests/test_lambdad.py` (new): `TestLambdad` subclasses `NumpyImageTestCase2D`, imports `Lambdad` from `monai.transforms.utility.dictionary`. `test_lambdad_identity` and `test_lambdad_slicing` use `self.imt` as `img` with `keys` set to its keys, comparing results with the direct output via `np.allclose`.
- Do not edit existing tests.

## Behavioral acceptance criteria
- `Lambdad` applies a callable such as `torch.nn.Sequential` whole to each listed value, never per child.
- `LambdaD` and `LambdaDict` resolve to `Lambdad` from `monai.transforms`.
