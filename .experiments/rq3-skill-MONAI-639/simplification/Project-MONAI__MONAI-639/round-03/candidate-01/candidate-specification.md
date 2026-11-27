## Goals
Add vanilla `Lambda` and dictionary-based `Lambdad` transforms that apply one user-supplied callable to a value, or to the values under given keys.

## Module architecture
- `monai/transforms/utility/array.py`: add `Lambda` at the end, after `SimulateDelay`. `Callable` is already imported.
- `monai/transforms/utility/dictionary.py`:
  - Add `Callable` to the typing import, beside `Optional`.
  - Add `Lambda` to the array import list after `Identity`.
  - Add `Lambdad` after `ConcatItemsd`, before the alias block.
  - Append `LambdaD`, `LambdaDict`, `Lambdad` as the last alias line.
- `monai/transforms/__init__.py`: no edit; it already star-imports both modules.

## Implementation constraints
- `Lambdad` wraps a `Lambda` built from `func` and must not reimplement the call.
- Pass `func` directly: no sequence helpers (such as `ensure_tuple_rep` or `issequenceiterable`), per-key function lists, length checks, or extra `TypeError` or `ValueError` checks.
- Annotate `func` as `Callable` in both constructors and `keys` as `KeysCollection` in `Lambdad`. Constructors return `None`; `__call__` methods stay unannotated, as in sibling classes.
- Change no existing class, value, or output. Add no dependencies.

## API contracts
- `Lambda`: subclass of `Transform`. The constructor takes one required parameter `func`, positional or keyword, and stores it as attribute `func`. A non-callable `func` raises `AssertionError` via assert, with message exactly `func must be callable`. Never raise `TypeError`.
- `Lambda.__call__(img)`: returns `func(img)` unconverted.
- `Lambdad`: subclass of `MapTransform`. The constructor takes `keys` (passed to the base constructor) and one callable `func`; lists or tuples are unsupported. It builds a `Lambda` immediately, so an invalid `func` fails at construction, and stores it as `lambd`.
- `Lambdad.__call__(data)`: returns a new dict copy where each value whose key is in `keys` is replaced by `lambd` applied to it. Other values are unchanged, and the input dict is not modified.
- A callable that is also iterable, such as `torch.nn.Sequential`, is applied whole to each value; never split it or length-check it against `keys`.

## Documentation
- `Lambda` docstring: a summary paragraph, then a NumPy example keeping the first 4 entries of a `(10, 2, 2)` ones array along the first axis, printing shape `(4, 2, 2)`. Args: `func`, described as "Lambda/function to be applied."
- `Lambdad` docstring: a summary, then an example slicing the `label` value of a dict holding `image` and `label`, printing shape `(4, 2, 2)`. Args: `keys` (with a "See also" reference to `MapTransform`) and `func`.
- `docs/source/transforms.rst`: insert `Lambda` under "Vanilla Transforms" between `SimulateDelay` and `SplitChannel`, and `Lambdad` under "Dictionary-based Transforms" after `ConcatItemsd`, before "Transform Adaptors". Match neighbors: backticked heading, matching tilde underline, `autoclass`, `:members:`, `:special-members: __call__`.
- Add no CHANGELOG entry.

## Test requirements
- `tests/test_lambda.py`: `TestLambda` subclasses `NumpyImageTestCase2D` from `tests.utils`, imports `Lambda` from `monai.transforms.utility.array`, and uses `self.imt` as input.
  - `test_lambda_identity` and `test_lambda_slicing`: identity, and a function returning `x[:, :, :6, ::-2]`; output matches the direct output under `np.allclose`.
- `tests/test_lambdad.py`: `TestLambdad` subclasses `NumpyImageTestCase2D` from `tests.utils`, imports `Lambdad` from `monai.transforms.utility.dictionary`.
  - `test_lambdad_identity` and `test_lambdad_slicing`: dict with key `img` holding `self.imt`, `keys` equal to the dict's keys, same two functions; `img` matches the direct output under `np.allclose`.
- Do not edit or delete existing tests.

## Behavioral acceptance criteria
- `LambdaD` and `LambdaDict` resolve to `Lambdad` from `monai.transforms`.
- A non-callable `func` passed to `Lambda` raises `AssertionError`, as specified above.
