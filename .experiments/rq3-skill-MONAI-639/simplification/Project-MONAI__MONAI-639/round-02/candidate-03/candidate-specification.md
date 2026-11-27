## Goals
Add vanilla `Lambda` and dictionary-based `Lambdad` transforms. Each applies one user-supplied callable to an input value, or to the values under given keys.

## Module architecture
- `monai/transforms/utility/array.py`: add class `Lambda` at the end, after `SimulateDelay`. `Callable` is already imported.
- `monai/transforms/utility/dictionary.py`:
  - Add `Callable` to the typing import, next to `Optional`.
  - Add `Lambda` to the array import list, after `Identity`.
  - Add class `Lambdad` after `ConcatItemsd`, before the alias block.
  - Append alias chain `LambdaD`, `LambdaDict`, `Lambdad` as the last alias line, after `ConcatItemsD`.
- `monai/transforms/__init__.py`: no edit; it already star-imports both modules.

## Implementation constraints
- `Lambdad` wraps a `Lambda` built from `func`; it must not reimplement the call.
- Pass `func` directly. Do not route it through sequence helpers such as `ensure_tuple_rep` or `issequenceiterable`. Add no per-key function lists, length checks, or extra `TypeError` or `ValueError` checks.
- Annotations: `Lambda` constructor annotates `func` as `Callable`, returns `None`. `Lambdad` constructor annotates `keys` as `KeysCollection` and `func` as `Callable`, returns `None`. `__call__` methods are unannotated, as in sibling classes.
- Change no existing class, value, or output. Add no dependencies.

## API contracts
- `Lambda`: subclass of `Transform`. Constructor takes one required parameter `func`, positional or keyword, no default, stored as attribute `func`. If `func` is not callable, an assert statement raises `AssertionError` with message exactly `func must be callable`. Do not raise `TypeError`. Perform no arity checks.
- `Lambda.__call__(img)`: returns `func(img)` with no conversion.
- `Lambdad`: subclass of `MapTransform`. Constructor takes `keys`, passed to the base constructor, and `func`, a single callable. Lists or tuples of callables are unsupported. The constructor builds `lambd`, so a non-callable `func` fails at construction through `Lambda`'s `AssertionError`.
- `Lambdad` stores its `Lambda` instance as attribute `lambd`.
- `Lambdad.__call__(data)`: returns a new dict copy of `data` where each value whose key is in `keys` is replaced by `lambd` applied to it. Other keys are unchanged. The input dict is not modified.
- A callable that is also iterable, such as `torch.nn.Sequential`, is applied whole to each value. Never split it into per-child functions or length-check it against `keys`.

## Documentation
- `Lambda` docstring: one-paragraph summary, then a NumPy-only example: an array of ones with shape (10, 2, 2) and a `Lambda` whose `func` keeps the first 4 entries along the first axis; print the shape (4, 2, 2). Args has one entry, `func`, described as "Lambda/function to be applied."
- `Lambdad` docstring: summary, then an example with a dict holding `image` and `label`, applying a slice to `label`, and printing its shape (4, 2, 2). Args: `keys`, with a "See also" reference to `MapTransform`, and `func`.
- `docs/source/transforms.rst`:
  - Under "Vanilla Transforms", insert `Lambda` between `SimulateDelay` and `SplitChannel`.
  - Under "Dictionary-based Transforms", insert `Lambdad` after `ConcatItemsd`, before "Transform Adaptors".
  - Match neighboring entries: backticked heading, matching tilde underline, `autoclass` with `:members:` and `:special-members: __call__`.
- Add no CHANGELOG entry.

## Test requirements
- New `tests/test_lambda.py`: `TestLambda` subclasses `NumpyImageTestCase2D` from `tests.utils`, imports `Lambda` from `monai.transforms.utility.array`, uses `self.imt` as input.
  - `test_lambda_identity`: identity function; output matches the direct function output under `np.allclose`.
  - `test_lambda_slicing`: function returning `x[:, :, :6, ::-2]`; same comparison.
- New `tests/test_lambdad.py`: `TestLambdad` subclasses `NumpyImageTestCase2D` from `tests.utils`, imports `Lambdad` from `monai.transforms.utility.dictionary`.
  - `test_lambdad_identity`: dict with key `img` set to `self.imt`, `keys` set to the dict's keys, identity function; the `img` value matches the direct output under `np.allclose`.
  - `test_lambdad_slicing`: same setup with the slicing function.
- Use no list inputs or per-key function lists. Do not edit or delete existing tests.

## Behavioral acceptance criteria
- Non-callable `func` passed to `Lambda` raises `AssertionError` with message `func must be callable`.
- Iterable callable such as `torch.nn.Sequential` passed to `Lambdad` is applied whole to each listed key's value.
- After `Lambdad` runs, the input dict's values and values under unlisted keys are unchanged.
- `LambdaD` and `LambdaDict` resolve to the `Lambdad` class from `monai.transforms`.
