## Goals
Add a vanilla `Lambda` transform and a dictionary-based `Lambdad` transform. Each applies one user-supplied callable to a value, or to the values under given keys.

## Module architecture
- `monai/transforms/utility/array.py`: add class `Lambda` at the end, after `SimulateDelay`. `Callable` is already imported.
- `monai/transforms/utility/dictionary.py`:
  - Add `Callable` to the typing import, beside `Optional`.
  - Add `Lambda` to the array import list, after `Identity`.
  - Add class `Lambdad` after `ConcatItemsd`, before the alias block.
  - Append alias chain `LambdaD`, `LambdaDict`, `Lambdad` as the last alias line.
- `monai/transforms/__init__.py`: no edit.

## Implementation constraints
- `Lambdad` wraps a `Lambda` built from `func`; it must not reimplement the call.
- Pass `func` directly, with no sequence helpers, per-key function lists, or extra validation beyond what is specified.
- Annotate `func` as `Callable` in both constructors and `keys` as `KeysCollection` in `Lambdad`. Constructors return `None`. `__call__` methods are unannotated, as in sibling classes.
- Change no existing class, value, or output. Add no dependencies.

## API contracts
- `Lambda`: subclass of `Transform`. The constructor takes one required parameter `func` with no default, and stores it as attribute `func`. If `func` is not callable, raise `AssertionError` via an assert statement with message exactly `func must be callable`. Perform no arity checks and never raise `TypeError`.
- `Lambda.__call__(img)`: returns `func(img)` unconverted.
- `Lambdad`: subclass of `MapTransform`. The constructor takes `keys`, passed to the base constructor, and one callable `func`; lists or tuples of callables are unsupported. It builds its `Lambda` from `func` immediately, so an invalid `func` fails at construction, and stores it as attribute `lambd`.
- `Lambdad.__call__(data)`: returns a new dict copy of `data` where each value whose key is in `keys` is replaced by `lambd` applied to it. Other entries are unchanged, and the input dict is not modified.

## Documentation
- `Lambda` docstring: a one-paragraph summary and a NumPy-only example using a `Lambda` whose `func` keeps the first 4 entries of an all-ones (10, 2, 2) array along axis 0; print the shape (4, 2, 2). Args: `func`, "Lambda/function to be applied."
- `Lambdad` docstring: a summary and an example applying a slice to `label` in a dict holding `image` and `label`, printing shape (4, 2, 2). Args: `keys` (with a "See also" reference to `MapTransform`) and `func`.
- `docs/source/transforms.rst`: insert `Lambda` under "Vanilla Transforms" after `SimulateDelay`, and `Lambdad` under "Dictionary-based Transforms" after `ConcatItemsd`. Match neighbors' format: `autoclass`, `:members:`, `:special-members: __call__`.
- Add no CHANGELOG entry.

## Test requirements
- New `tests/test_lambda.py`: `TestLambda` subclasses `NumpyImageTestCase2D` from `tests.utils`, imports `Lambda` from `monai.transforms.utility.array`, and uses `self.imt` as input.
  - `test_lambda_identity`: identity function; output matches the direct output under `np.allclose`.
  - `test_lambda_slicing`: function returning `x[:, :, :6, ::-2]`; same comparison.
- New `tests/test_lambdad.py`: `TestLambdad` subclasses `NumpyImageTestCase2D`, imports `Lambdad` from `monai.transforms.utility.dictionary`.
  - `test_lambdad_identity`: dict with key `img` set to `self.imt`, `keys` set to the dict's keys, identity function; `img` matches the direct output under `np.allclose`.
  - `test_lambdad_slicing`: same setup with the slicing function.
- Do not edit or delete existing tests.

## Behavioral acceptance criteria
- A non-callable `func` passed to `Lambda` raises `AssertionError` with message `func must be callable`.
- A callable that is also iterable, such as `torch.nn.Sequential`, passed to `Lambdad` is applied whole to each listed value, never split per child.
- After `Lambdad` runs, the input dict's values and the values under unlisted keys are unchanged.
- `LambdaD` and `LambdaDict` resolve to the `Lambdad` class from `monai.transforms`.
