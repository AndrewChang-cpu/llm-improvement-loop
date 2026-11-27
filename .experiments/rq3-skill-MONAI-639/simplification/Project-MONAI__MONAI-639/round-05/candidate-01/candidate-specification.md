## Goals
Add vanilla `Lambda` and dictionary `Lambdad` transforms applying a user-supplied callable to a value or to values under given keys.

## Module architecture
- `monai/transforms/utility/array.py`: add `Lambda` at the end, after `SimulateDelay`. `Callable` is already imported.
- `monai/transforms/utility/dictionary.py`: import `Callable` from typing and `Lambda` from the array module after `Identity`; add `Lambdad` after `ConcatItemsd`, before the aliases; append aliases `LambdaD` and `LambdaDict` for `Lambdad`.
- `monai/transforms/__init__.py`: no edit.

## Implementation constraints
- `Lambdad` wraps a `Lambda` built from `func`; it must not reimplement the call.
- Pass `func` directly, with no helpers or extra validation.
- Annotate `func` as `Callable` in both constructors and `keys` as `KeysCollection` in `Lambdad`. Constructors return `None`; `__call__` stays unannotated.
- Change no existing code, add no dependencies, and add no CHANGELOG entry.

## API contracts
- `Lambda`: subclass of `Transform`. The constructor takes one required parameter `func`, stored as attribute `func`. If `func` is not callable, raise `AssertionError` via an assert statement with message exactly `func must be callable`. Perform no arity checks and never raise `TypeError`.
- `Lambda.__call__(img)`: returns `func(img)` unconverted.
- `Lambdad`: subclass of `MapTransform`. The constructor takes `keys` and one callable `func` (lists or tuples of callables are unsupported), passes `keys` to the base constructor, and immediately builds `lambd`, a `Lambda` from `func`, so invalid `func` fails at construction.
- `Lambdad.__call__(data)`: returns a copy of `data` with values under `keys` replaced by `lambd` applied to them. Other entries are unchanged; the input dict is not modified.

## Documentation
- `Lambda` docstring: summary and a NumPy-only example slicing the first 4 entries of an all-ones (10, 2, 2) array along axis 0, printing shape (4, 2, 2). Args: `func`, "Lambda/function to be applied."
- `Lambdad` docstring: summary and an example slicing `label` in a dict with `image` and `label`, printing shape (4, 2, 2). Args: `keys` (with a "See also" reference to `MapTransform`) and `func`.
- `docs/source/transforms.rst`: add `Lambda` under "Vanilla Transforms" after `SimulateDelay`, and `Lambdad` under "Dictionary-based Transforms" after `ConcatItemsd`, matching neighbors' directives.

## Test requirements
- `tests/test_lambda.py`: `TestLambda` subclasses `NumpyImageTestCase2D` from `tests.utils`, imports `Lambda` from `monai.transforms.utility.array`, and uses `self.imt`. `test_lambda_identity` and `test_lambda_slicing` (`x[:, :, :6, ::-2]`) compare output to the direct output with `np.allclose`.
- `tests/test_lambdad.py`: `TestLambdad` subclasses `NumpyImageTestCase2D` and imports `Lambdad` from `monai.transforms.utility.dictionary`. `test_lambdad_identity` and `test_lambdad_slicing` pass a dict with `img` set to `self.imt` and `keys` set to the dict's keys; `img` matches the direct output with `np.allclose`.
- Do not edit or delete existing tests.

## Behavioral acceptance criteria
- Iterable callables such as `torch.nn.Sequential` passed to `Lambdad` apply whole to each listed value, never per child.
- `LambdaD` and `LambdaDict` resolve to `Lambdad` from `monai.transforms`.
