## Goals
Add a vanilla `Lambda` transform and a dictionary-based `Lambdad` transform. Each applies one user-supplied callable to an input value, or to the values under given keys.

## Module architecture
- `monai/transforms/utility/array.py`: add class `Lambda` at the end, after `SimulateDelay`. `Callable` is already imported.
- `monai/transforms/utility/dictionary.py`:
  - Add `Callable` to the existing typing import, next to `Optional`.
  - Add `Lambda` to the existing array import list, after `Identity`.
  - Add class `Lambdad` after `ConcatItemsd` and before the alias block.
  - Append one alias chain as the last line of the alias block, after `ConcatItemsD`: `LambdaD`, `LambdaDict`, then `Lambdad`.
- `monai/transforms/__init__.py`: no edit; it already star-imports both modules.

## Implementation constraints
- `Lambdad` wraps a `Lambda` built from its `func` argument; it must not reimplement the call.
- Pass `func` directly. Do not route it through a sequence helper such as `ensure_tuple_rep` or `issequenceiterable`. Add no per-key function lists, length checks, or extra `TypeError` or `ValueError` checks for `func`.
- Annotations: the `Lambda` constructor annotates `func` as `Callable` and returns `None`. The `Lambdad` constructor annotates `keys` as `KeysCollection` and `func` as `Callable`, and returns `None`. `__call__` methods are unannotated, as in sibling classes.
- Change no existing class, value, or output. Add no dependencies.

## API contracts
- `Lambda`: subclass of `Transform`. The constructor takes one required parameter `func`, positional or keyword, with no default, and stores it as attribute `func`. If `func` is not callable, raise `AssertionError` through an assert statement with message exactly `func must be callable`. Do not raise `TypeError`. Perform no arity checks.
- `Lambda.__call__(img)`: returns `func(img)` with no conversion.
- `Lambdad`: subclass of `MapTransform`. The constructor takes `keys`, passed to the base constructor, and `func`, a single callable. Lists or tuples of callables are unsupported; a non-callable `func` fails through `Lambda`'s `AssertionError`.
- `Lambdad` stores its `Lambda` instance as attribute `lambd`.
- `Lambdad.__call__(data)`: returns a new dict copy of `data` in which each value whose key is in `keys` is replaced by `lambd` applied to that value. Other keys are unchanged. The input dict is not modified.
- A callable that is also iterable, such as `torch.nn.Sequential`, is applied whole to each value. Never split it into per-child functions or length-check it against `keys`.

## Workflows
1. `Lambda` construction: check callability, then store `func`.
2. `Lambda` call: return `func` applied to `img`.
3. `Lambdad` construction: call the base constructor with `keys`, then build `lambd` from `func`, so an invalid `func` fails at construction.
4. `Lambdad` call: copy the input dict, apply `lambd` to each listed key's value, and return the copy.

## Documentation
- `Lambda` docstring: a one-paragraph summary, then a NumPy-only example. Use an array of ones with shape (10, 2, 2) and a `Lambda` whose `func` keeps the first 4 entries along the first axis; print the shape (4, 2, 2). The Args section has one entry, `func`, described as "Lambda/function to be applied."
- `Lambdad` docstring: a summary, then an example with a dict holding keys `image` and `label`, applying a slice to `label`, and printing its shape (4, 2, 2). Args: `keys`, with a "See also" reference to `MapTransform`, and `func`.
- `docs/source/transforms.rst`:
  - Under "Vanilla Transforms", insert a `Lambda` entry between `SimulateDelay` and `SplitChannel`.
  - Under "Dictionary-based Transforms", insert a `Lambdad` entry after `ConcatItemsd` and before "Transform Adaptors".
  - Follow each neighbor's format: backticked heading, tilde underline of matching length, `autoclass` directive, `:members:`, and `:special-members: __call__`.
- Add no CHANGELOG entry.

## Test requirements
- New `tests/test_lambda.py`: class `TestLambda` subclasses `NumpyImageTestCase2D` from `tests.utils`, imports `Lambda` from `monai.transforms.utility.array`, and uses `self.imt` as input.
  - `test_lambda_identity`: identity function; `Lambda` output matches the function's direct output under `np.allclose`.
  - `test_lambda_slicing`: function returning `x[:, :, :6, ::-2]`; same comparison.
- New `tests/test_lambdad.py`: class `TestLambdad` subclasses `NumpyImageTestCase2D` from `tests.utils`, imports `Lambdad` from `monai.transforms.utility.dictionary`.
  - `test_lambdad_identity`: dict with key `img` set to `self.imt`, `keys` set to the dict's keys, identity function; the `img` value matches the direct output under `np.allclose`.
  - `test_lambdad_slicing`: same setup with the slicing function.
- Use no list inputs or per-key function lists. Do not edit or delete existing tests.

## Behavioral acceptance criteria
- A non-callable `func` passed to `Lambda` raises `AssertionError` with message `func must be callable`.
- A callable that is also iterable, such as `torch.nn.Sequential`, passed to `Lambdad` is applied whole to each listed key's value.
- After `Lambdad` runs, the input dict's values and the values under keys outside `keys` are unchanged.
- `LambdaD` and `LambdaDict` resolve to the `Lambdad` class from `monai.transforms`.
