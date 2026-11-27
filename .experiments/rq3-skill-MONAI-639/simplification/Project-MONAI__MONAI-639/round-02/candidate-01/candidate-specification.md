## Goals
Add a vanilla `Lambda` transform and a dictionary-based `Lambdad` transform. Each applies one user-supplied callable to an input, or to the values under given keys.

## Module architecture
- `monai/transforms/utility/array.py`: append class `Lambda` after `SimulateDelay`.
- `monai/transforms/utility/dictionary.py`:
  - Add `Callable` to the existing typing import, beside `Optional`.
  - Add `Lambda` to the existing array import list, after `Identity`.
  - Add class `Lambdad` after `ConcatItemsd` and before the alias block.
  - Append alias chain `LambdaD`, `LambdaDict`, `Lambdad` after `ConcatItemsD`.
- `monai/transforms/__init__.py`: no edit; it already star-imports both modules.

## Implementation constraints
- `Lambdad` wraps a `Lambda` built from `func`; it must not reimplement the call.
- Pass `func` directly. Do not use sequence helpers such as `ensure_tuple_rep` or `issequenceiterable`, and add no per-key function lists or length checks.
- Annotate `Lambda`'s `func` as `Callable`. Annotate `Lambdad`'s `keys` as `KeysCollection` and `func` as `Callable`. Constructors return `None`; `__call__` methods stay unannotated.
- Change no existing class, value, or output. Add no dependencies.

## API contracts
- `Lambda`: subclass of `Transform`. Constructor takes one required parameter `func`, stored as attribute `func`. If `func` is not callable, an assert statement raises `AssertionError` with message exactly `func must be callable`. Do not raise `TypeError`. Perform no arity checks.
- `Lambda.__call__(img)`: returns `func(img)`, unconverted.
- `Lambdad`: subclass of `MapTransform`. Constructor takes `keys`, passed to the base constructor, and `func`, a single callable. Lists or tuples of callables are unsupported; a non-callable `func` fails through `Lambda`'s assertion. Store the `Lambda` as attribute `lambd`.
- `Lambdad.__call__(data)`: returns a new dict copy of `data` in which each value whose key is in `keys` is replaced by `lambd` applied to it. Other entries are unchanged, and the input dict is not modified.
- An iterable callable, such as `torch.nn.Sequential`, is applied whole to each value. Never split it into per-child functions or check its length against `keys`.

## Workflows
1. `Lambda` construction checks callability, then stores `func`. `Lambda` call returns `func` applied to `img`.
2. `Lambdad` construction calls the base constructor with `keys`, then builds `lambd`, so an invalid `func` fails at construction.
3. `Lambdad` call copies the input dict, applies `lambd` to each listed key's value, and returns the copy.

## Documentation
- `Lambda` docstring: a one-paragraph summary, then a NumPy-only example. Use an array of ones with shape (10, 2, 2) and a `Lambda` whose `func` keeps the first 4 entries along the first axis; print the shape (4, 2, 2). Args lists only `func`: "Lambda/function to be applied."
- `Lambdad` docstring: a summary, then an example with keys `image` and `label`, applying a slice to `label`, printing its shape (4, 2, 2). Args: `keys`, with a "See also" reference to `MapTransform`, and `func`.
- `docs/source/transforms.rst`: under "Vanilla Transforms", insert `Lambda` between `SimulateDelay` and `SplitChannel`. Under "Dictionary-based Transforms", insert `Lambdad` after `ConcatItemsd` and before "Transform Adaptors". Match neighbors: backticked heading, tilde underline of equal length, `autoclass` directive, `:members:`, and `:special-members: __call__`.
- Add no CHANGELOG entry.

## Test requirements
- New `tests/test_lambda.py`: class `TestLambda` subclasses `NumpyImageTestCase2D` from `tests.utils`, imports `Lambda` from `monai.transforms.utility.array`, and uses `self.imt` as input.
  - `test_lambda_identity`: identity function; output matches the direct function output under `np.allclose`.
  - `test_lambda_slicing`: function returning `x[:, :, :6, ::-2]`; same comparison.
- New `tests/test_lambdad.py`: class `TestLambdad` subclasses `NumpyImageTestCase2D`, imports `Lambdad` from `monai.transforms.utility.dictionary`.
  - `test_lambdad_identity`: dict with key `img` set to `self.imt`, `keys` set to the dict's keys, identity function; the `img` value matches the direct output under `np.allclose`.
  - `test_lambdad_slicing`: same setup with the slicing function.
- Use no list inputs or per-key function lists. Do not edit or delete existing tests.

## Behavioral acceptance criteria
- A non-callable `func` passed to `Lambda` raises `AssertionError` with message `func must be callable`.
- An iterable callable such as `torch.nn.Sequential` passed to `Lambdad` is applied whole to each listed key's value.
- After `Lambdad` runs, the input dict and the values under unlisted keys are unchanged.
- `LambdaD` and `LambdaDict` resolve to `Lambdad` from `monai.transforms`.
