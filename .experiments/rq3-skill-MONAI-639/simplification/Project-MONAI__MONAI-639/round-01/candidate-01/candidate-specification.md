## Goals
Add a vanilla `Lambda` transform and a dictionary-based `Lambdad` transform that apply one user-supplied callable to an input value, or to the values under given keys.

## Module architecture
- `monai/transforms/utility/array.py`: add class `Lambda` at the end, after `SimulateDelay`. `Callable` is already imported; add no import.
- `monai/transforms/utility/dictionary.py`:
  - Add `Callable` to the existing typing import, alongside `Optional`.
  - Add `Lambda` to the existing array import list, after `Identity`.
  - Add class `Lambdad` after `ConcatItemsd`, before the alias block.
  - Append one alias chain as the last alias line, after `ConcatItemsD`: `LambdaD`, `LambdaDict`, then `Lambdad`.
- `monai/transforms/__init__.py`: no edit; it already star-imports both modules.
- `docs/source/transforms.rst`: see Documentation.
- Edit no other files.

## Implementation constraints
- `Lambdad` wraps a `Lambda` built from its `func`; it must not reimplement the call.
- Pass `func` directly. Do not use sequence helpers such as `ensure_tuple_rep` or `issequenceiterable`, and do not add per-key function lists, length checks, or extra `TypeError` or `ValueError` checks for `func`.
- Annotations: `Lambda.__init__` takes `func` annotated `Callable` and returns `None`. `Lambdad.__init__` takes `keys` annotated `KeysCollection` and `func` annotated `Callable`, and returns `None`. `__call__` methods stay unannotated, as in sibling classes.
- Change no existing class, value, or output. Add no dependencies.

## API contracts
- `Lambda`: subclass of `Transform`. The constructor takes one required parameter `func`, positional or keyword, with no default, and stores it as attribute `func`. If `func` is not callable, raise `AssertionError` via an assert statement with message exactly `func must be callable`, not `TypeError`. Perform no arity checks.
- `Lambda.__call__(img)`: returns `func(img)` with no conversion.
- `Lambdad`: subclass of `MapTransform`. The constructor takes `keys` (type `KeysCollection`, passed to the base constructor) and `func` (type `Callable`, required). `func` is a single callable only; lists or tuples are unsupported, and a non-callable fails through `Lambda`'s `AssertionError`.
- `Lambdad` stores its `Lambda` as attribute `lambd`.
- `Lambdad.__call__(data)`: returns a new dict copy of `data` in which each value whose key is in `keys` is replaced by `lambd` applied to that value. Other keys are unchanged. The input dict is not modified.
- A callable that is also iterable, such as `torch.nn.Sequential`, is applied whole to each value. Never split it into per-child functions or length-check it against `keys`.

## Workflows
1. `Lambda` construction: check callability, then store `func`.
2. `Lambda` call: return `func` applied to `img`.
3. `Lambdad` construction: call the base constructor with `keys`, then build `lambd` from `func`. An invalid `func` fails here, not at call time.
4. `Lambdad` call: copy the input dict, apply `lambd` to each listed key's value, and return the copy.

## Documentation
- `Lambda` docstring: a one-paragraph summary, then a NumPy-only example: an array of ones with shape (10, 2, 2), a `Lambda` whose `func` keeps the first 4 entries along the first axis, and the printed shape (4, 2, 2). Show no list inputs or outputs. Args has one entry, `func`, described as "Lambda/function to be applied."
- `Lambdad` docstring: a summary, then an example with a dict holding `image` and `label`, applying a slice to `label`, and printing its shape (4, 2, 2). Args: `keys` (with a "See also" reference to `MapTransform`) and `func`.
- `docs/source/transforms.rst`:
  - Under "Vanilla Transforms", insert a `Lambda` entry between `SimulateDelay` and `SplitChannel`.
  - Under "Dictionary-based Transforms", insert a `Lambdad` entry after `ConcatItemsd` and before "Transform Adaptors".
  - Use the neighbors' format: backticked heading, tilde underline of equal length, `autoclass` directive, `:members:`, and `:special-members: __call__`.
- Add no CHANGELOG entry.

## Test requirements
- `tests/test_lambda.py` (new): class `TestLambda` subclasses `NumpyImageTestCase2D` from `tests.utils`, imports `Lambda` from `monai.transforms.utility.array`, and uses `self.imt` as input.
  - `test_lambda_identity`: identity function; output matches the direct function output under `np.allclose`.
  - `test_lambda_slicing`: function returning `x[:, :, :6, ::-2]`; compare the same way.
- `tests/test_lambdad.py` (new): class `TestLambdad` subclasses `NumpyImageTestCase2D` from `tests.utils`, imports `Lambdad` from `monai.transforms.utility.dictionary`.
  - `test_lambdad_identity`: dict with key `img` set to `self.imt`, `keys` set to the dict's keys, identity function; the `img` value matches the direct output under `np.allclose`.
  - `test_lambdad_slicing`: same setup with the slicing function.
- Use no list inputs or per-key function lists in tests. Edit or delete no existing tests.

## Behavioral acceptance criteria
- A non-callable `func` passed to `Lambda` raises `AssertionError` with message `func must be callable`.
- A callable that is also iterable (for example `torch.nn.Sequential`) passed to `Lambdad` is applied whole to each listed key's value.
- After `Lambdad` runs, the input dict's values and keys not in `keys` are unchanged.
- `LambdaD` and `LambdaDict` resolve to the `Lambdad` class from `monai.transforms`.
