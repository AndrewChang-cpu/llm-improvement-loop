## Goals
Add a vanilla `Lambda` transform and a dictionary-based `Lambdad` transform that apply one user-supplied callable to an input value, or to the values stored under given keys.

## Module architecture
- `monai/transforms/utility/array.py`: add class `Lambda` at the end of the file, after `SimulateDelay`. This file already imports `Callable`; do not add an import.
- `monai/transforms/utility/dictionary.py`:
  - The existing typing import gains the name `Callable`, alongside `Optional`.
  - The existing import list from the array module gains the name `Lambda`, after `Identity`.
  - Add class `Lambdad` after `ConcatItemsd` and before the alias block.
  - Append one alias assignment chain as the last line of the alias block, after the `ConcatItemsD` line. Its names, in order, are `LambdaD`, `LambdaDict`, and the class `Lambdad`.
- `monai/transforms/__init__.py`: no edit. It already star-imports both modules.
- `docs/source/transforms.rst`: see Documentation.
- Edit no other files.

## Implementation constraints
- `Lambdad` wraps a `Lambda` instance built from its `func` argument. It must not reimplement the call.
- Do not pass `func` through a sequence helper such as `ensure_tuple_rep` or `issequenceiterable`. Do not add a per-key list form, a length check, or any extra `TypeError` or `ValueError` for `func`.
- Annotations: `Lambda.__init__` has parameter `func: Callable` and return annotation `None`. `Lambdad.__init__` has parameter `keys: KeysCollection` and parameter `func: Callable`, with return annotation `None`. `__call__` methods are unannotated, as in sibling classes.
- Do not change any existing class, value, or output. Add no dependencies.

## API contracts
- `Lambda`: subclass of `Transform`. Constructor takes one required parameter named `func`, positional or keyword, with no default. It stores `func` as attribute `func`. If `func` is not callable, raise `AssertionError` by an assert statement with message exactly `func must be callable`. Do not raise `TypeError` for this case. No arity checks.
- `Lambda.__call__(img)`: returns the result of calling `func` with `img`, with no conversion.
- `Lambdad`: subclass of `MapTransform`. Constructor takes `keys` (type `KeysCollection`, passed to the base constructor) and `func` (type `Callable`, required). `func` is a single callable only. Lists or tuples of callables are not supported; a non-callable `func` fails through `Lambda`'s `AssertionError`.
- `Lambdad` stores its `Lambda` instance as attribute `lambd`.
- `Lambdad.__call__(data)`: creates a new dict copy of `data`, replaces each value whose key is in `keys` with `lambd` applied to that value, and returns the copy. Keys not listed are unchanged. The input dict is not modified.
- A callable that is also iterable, such as `torch.nn.Sequential`, is applied whole to each value. It is never split into per-child functions and never length-checked against `keys`.

## Workflows
1. `Lambda` construction: check callability (raises as above), then store `func`.
2. `Lambda` call: return `func` applied to `img`.
3. `Lambdad` construction: call the base constructor with `keys`, then build `lambd` from `func`. An invalid `func` fails here, at construction, not at call time.
4. `Lambdad` call: copy the input dict, apply `lambd` to each listed key's value, return the copy.

## Documentation
- `Lambda` class docstring: one-paragraph summary, then an example on NumPy arrays only. Example: an array of ones with shape (10, 2, 2), a `Lambda` whose `func` keeps the first 4 entries along the first axis, and the printed shape (4, 2, 2). Do not show list inputs or list outputs. The Args section has one entry, `func`, described as "Lambda/function to be applied."
- `Lambdad` class docstring: summary, then an example with a dict holding keys `image` and `label`, applying a slice to `label`, and printing its shape (4, 2, 2). Args: `keys` (with the "See also" reference to `MapTransform`) and `func`.
- `docs/source/transforms.rst`:
  - Under "Vanilla Transforms", insert a `Lambda` entry between the `SimulateDelay` entry and the `SplitChannel` entry. Use the same format as its neighbors: backticked heading, underline of tildes with the same length as the heading, `autoclass` directive, `:members:`, and `:special-members: __call__`.
  - Under "Dictionary-based Transforms", insert a `Lambdad` entry in the same format, after the `ConcatItemsd` entry and before the "Transform Adaptors" heading.
- Do not add a CHANGELOG entry.

## Test requirements
- `tests/test_lambda.py` (new file): class `TestLambda` subclassing `NumpyImageTestCase2D`, imported from `tests.utils`. Import `Lambda` from `monai.transforms.utility.array`. Use `self.imt` as input.
  - `test_lambda_identity`: an identity function; the `Lambda` output must match the function's direct output under `np.allclose`.
  - `test_lambda_slicing`: a function returning `x[:, :, :6, ::-2]`; compare the same way.
- `tests/test_lambdad.py` (new file): class `TestLambdad` subclassing `NumpyImageTestCase2D`, imported from `tests.utils`. Import `Lambdad` from `monai.transforms.utility.dictionary`.
  - `test_lambdad_identity`: a dict with key `img` set to `self.imt`, `keys` set to the dict's keys, identity function; the `img` value must match the function's direct output under `np.allclose`.
  - `test_lambdad_slicing`: same setup with the slicing function.
- Do not use list inputs or per-key function lists in tests. Do not edit or delete existing tests.

## Behavioral acceptance criteria
- A non-callable `func` passed to `Lambda` raises `AssertionError` with message `func must be callable`.
- A callable that is also iterable (for example `torch.nn.Sequential`) passed to `Lambdad` is applied whole to each listed key's value.
- After `Lambdad` runs, the input dict's values are unchanged, and keys not in `keys` are unchanged.
- `LambdaD` and `LambdaDict` resolve to the `Lambdad` class from `monai.transforms`.

