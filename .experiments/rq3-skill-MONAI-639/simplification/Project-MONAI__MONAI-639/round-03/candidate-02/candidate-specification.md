## Goals
Add vanilla `Lambda` and dictionary-based `Lambdad` transforms. Each applies one user-supplied callable to an input value, or to the values under given keys.

## Module architecture
- `monai/transforms/utility/array.py`: add class `Lambda` after `SimulateDelay`. `Callable` is already imported.
- `monai/transforms/utility/dictionary.py`:
  - Add `Callable` beside `Optional` in the typing import.
  - Add `Lambda` after `Identity` in the array import list.
  - Add class `Lambdad` after `ConcatItemsd` and before the alias block.
  - Append alias line `LambdaD = LambdaDict = Lambdad` as the last line.
- `monai/transforms/__init__.py`: no edit, since it star-imports both modules.

## Implementation constraints
- `Lambdad` wraps a `Lambda` built from `func` and must not reimplement the call.
- Pass `func` directly. Do not add sequence helpers (such as `ensure_tuple_rep`), per-key function lists, length checks, or extra error checks.
- Annotate `func` as `Callable` in both constructors and `keys` as `KeysCollection` in `Lambdad`. Constructors return `None`. `__call__` methods stay unannotated.
- Change no existing class, value, or output. Add no dependencies.

## API contracts
- `Lambda`: subclass of `Transform`. The constructor takes one required parameter `func`, positional or keyword, and stores it as attribute `func`. If `func` is not callable, raise `AssertionError` with message exactly `func must be callable`; perform no other checks, including arity checks.
- `Lambda` call: takes one input and returns `func` applied to it, unchanged.
- `Lambdad`: subclass of `MapTransform`. The constructor takes `keys`, passed to the base constructor, and one callable `func`; lists or tuples are unsupported. It immediately builds `self.lambd` as a `Lambda` from `func`, so an invalid `func` fails at construction.
- `Lambdad` call: takes a dict `data` and returns a new dict copy, replacing each value whose key is in `keys` with `self.lambd` applied to it. Other entries and the input dict stay unchanged.
- A callable that is also iterable, such as `torch.nn.Sequential`, is applied whole to each value; never split it into per-child functions or length-check it against `keys`.

## Documentation
- `Lambda` docstring: one-paragraph summary, then a NumPy-only example. Use ones of shape (10, 2, 2) and a `Lambda` whose `func` keeps the first 4 entries along the first axis; print the shape (4, 2, 2). Args lists `func` as "Lambda/function to be applied."
- `Lambdad` docstring: summary, then an example applying a slice to `label` in a dict holding `image` and `label`; print its shape (4, 2, 2). Args: `keys`, with a "See also" reference to `MapTransform`, and `func`.
- `docs/source/transforms.rst`: insert `Lambda` under "Vanilla Transforms" between `SimulateDelay` and `SplitChannel`; insert `Lambdad` under "Dictionary-based Transforms" after `ConcatItemsd`, before "Transform Adaptors". Match adjacent entries: backticked heading, matching tilde underline, `autoclass` directive, `:members:`, and `:special-members: __call__`.
- No CHANGELOG entry.

## Test requirements
- `tests/test_lambda.py`: `TestLambda` subclasses `NumpyImageTestCase2D` from `tests.utils`, imports `Lambda`, and uses `self.imt` as input. Add `test_lambda_identity` (identity function) and `test_lambda_slicing` (function returning `x[:, :, :6, ::-2]`), each comparing output with the direct output under `np.allclose`.
- `tests/test_lambdad.py`: `TestLambdad` subclasses `NumpyImageTestCase2D` from `tests.utils` and imports `Lambdad`. Add `test_lambdad_identity` and `test_lambdad_slicing`. Each uses a dict with key `img` holding `self.imt` and `keys` set to the dict's keys, then compares `img` with the direct output under `np.allclose`.
- Do not edit or delete existing tests.

## Behavioral acceptance criteria
- Non-callable `func` raises `AssertionError` for `Lambda`; `LambdaD` and `LambdaDict` resolve to `Lambdad` from `monai.transforms`.
