## Goals
Add a vanilla `Lambda` transform and a dictionary-based `Lambdad` transform. Each applies one user-supplied callable to a value, or to values under given keys.

## Module architecture
- `monai/transforms/utility/array.py`: add class `Lambda` at the end, after `SimulateDelay`. Add no import; `Callable` is already imported.
- `monai/transforms/utility/dictionary.py`:
  - Add `Callable` to the existing typing import, alongside `Optional`.
  - Add `Lambda` to the array-module import list, after `Identity`.
  - Add class `Lambdad` after `ConcatItemsd` and before the alias block.
  - Append one alias chain as the last line of the alias block, after the `ConcatItemsD` line. Names, in order: `LambdaD`, `LambdaDict`, then the class `Lambdad`.
- `monai/transforms/__init__.py`: no edit; it already star-imports both modules.
- `docs/source/transforms.rst`: see Documentation.
- Edit no other files.

## Implementation constraints
- `Lambdad` wraps a `Lambda` built from its `func` argument. It must not reimplement the call.
- Do not pass `func` through a sequence helper such as `ensure_tuple_rep` or `issequenceiterable`. Do not add per-key function lists, length checks, or extra `TypeError` or `ValueError` checks for `func`.
- Annotations: `Lambda.__init__` takes `func` annotated `Callable` and returns `None`. `Lambdad.__init__` takes `keys` annotated `KeysCollection` and `func` annotated `Callable`, and returns `None`. `__call__` methods are unannotated, as in sibling classes.
- Change no existing class, value, or output. Add no dependencies.

## API contracts
- `Lambda`: subclass of `Transform`. The constructor takes one required parameter, `func`, positional or keyword, with no default, and stores it as attribute `func`. If `func` is not callable, raise `AssertionError` via an assert statement with message exactly `func must be callable`. No `TypeError` and no arity checks.
- `Lambda.__call__(img)`: returns `func` applied to `img`, with no conversion.
- `Lambdad`: subclass of `MapTransform`. The constructor takes `keys` (type `KeysCollection`, passed to the base constructor) and `func` (type `Callable`, required). `func` must be a single callable. Lists or tuples of callables are unsupported; a non-callable `func` raises `Lambda`'s `AssertionError`.
- `Lambdad` stores its `Lambda` instance as attribute `lambd`.
- `Lambdad.__call__(data)`: creates a new dict copy of `data`, replaces each value whose key is in `keys` with `lambd` applied to that value, and returns the copy. Unlisted keys are unchanged. The input dict is not modified.
- A callable that is also iterable, such as `torch.nn.Sequential`, is applied whole to each value. Never split it into per-child functions or length-check it against `keys`.

## Workflows
1. `Lambda` construction: check callability, then store `func`.
2. `Lambda` call: return `func` applied to `img`.
3. `Lambdad` construction: call the base constructor with `keys`, then build `lambd` from `func`. An invalid `func` fails here, not at call time.
4. `Lambdad` call: copy the input dict, apply `lambd` to each listed key's value, return the copy.

## Documentation
- `Lambda` docstring: a summary, then a NumPy-only example: an array of ones shaped (10, 2, 2), a `Lambda` whose `func` keeps the first 4 entries along axis 0, and the printed shape (4, 2, 2). Show no list inputs. The Args section has one entry, `func`, described as "Lambda/function to be applied."
- `Lambdad` docstring: a summary, then an example with a dict holding `image` and `label`, applying a slice to `label`, and printing its shape (4, 2, 2). Args: `keys` (with a "See also" reference to `MapTransform`) and `func`.
- `docs/source/transforms.rst`:
  - Under "Vanilla Transforms", insert a `Lambda` entry between the `SimulateDelay` and `SplitChannel` entries, in the neighbors' format (backticked heading, equal-length tilde underline, `autoclass`, `:members:`, `:special-members: __call__`).
  - Under "Dictionary-based Transforms", insert a `Lambdad` entry in the same format after `ConcatItemsd` and before "Transform Adaptors".
- Add no CHANGELOG entry.

## Test requirements
- New file `tests/test_lambda.py`: class `TestLambda` subclasses `NumpyImageTestCase2D` (from `tests.utils`) and imports `Lambda` from `monai.transforms.utility.array`. Use `self.imt` as input.
  - `test_lambda_identity`: identity function; `Lambda` output matches the function's direct output under `np.allclose`.
  - `test_lambda_slicing`: function returning `x[:, :, :6, ::-2]`; compare the same way.
- New file `tests/test_lambdad.py`: class `TestLambdad` subclasses `NumpyImageTestCase2D` (from `tests.utils`) and imports `Lambdad` from `monai.transforms.utility.dictionary`.
  - `test_lambdad_identity`: dict with key `img` set to `self.imt`, `keys` set to its keys, identity function; the `img` value matches the function's direct output under `np.allclose`.
  - `test_lambdad_slicing`: same setup with the slicing function.
- Use no list inputs or per-key function lists in tests. Edit or delete no existing tests.

## Behavioral acceptance criteria
- A non-callable `func` passed to `Lambda` raises `AssertionError` with message `func must be callable`.
- Iterable callables such as `torch.nn.Sequential` passed to `Lambdad` are applied whole to each listed key's value.
- After `Lambdad` runs, input dict values and unlisted keys are unchanged.
- `LambdaD` and `LambdaDict` resolve to the `Lambdad` class from `monai.transforms`.
