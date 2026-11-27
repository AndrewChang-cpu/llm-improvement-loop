Lambda and Lambdad transforms

## API contracts
- `Lambda` (class in monai/transforms/utility/array.py), subclass of `Transform`. Constructor: one required parameter `func`, type `Callable`, no default; stores it as attribute `func`. Non-callable `func` fails an `assert` check with the literal message `func must be callable`, raising `AssertionError`. Accepts keyword `func=`.
- `Lambda.__call__`: one argument `img`; returns the result of `func(img)` unchanged. No copy, no type checks, no extra arguments.
- `Lambdad` (class in monai/transforms/utility/dictionary.py), subclass of `MapTransform`. Constructor parameters in order: `keys` (type `KeysCollection`, required), then `func` (type `Callable`, required, no default). Return annotation `None`.
- `Lambdad` construction: call the `MapTransform` base with `keys` first (inherits key normalization and validation, so empty keys are rejected there); then create `Lambda(func)` stored as attribute `lambd`. A non-callable `func` therefore raises `AssertionError` from `Lambda`.
- `Lambdad.__call__`: one argument `data`. Shallow-copies the mapping, replaces the value of each key in `self.keys` with `lambd(value)`, returns the copy. Keys not listed are unchanged; the input mapping is not mutated. `keys` accepts any iterable that `MapTransform` accepts, including a dict keys view.
- `func` is always one callable. Do not accept a sequence of callables. A callable that is also iterable (for example a torch `nn.Sequential`) is applied whole to each key, never split into children.

## Implementation constraints
- Build `Lambda` directly on `Transform` and `Lambdad` on `MapTransform`; `Lambdad` delegates per-value work to its `Lambda` (no duplicate call logic).
- Use an `assert` statement for the callable check, not `raise`. Do not use `ensure_tuple_rep` or any sequence-splitting helper for `func`.
- Annotate `func: Callable` in both classes and `keys: KeysCollection` in `Lambdad`.
- In dictionary.py, change the existing `from typing import Optional` line to also import `Callable` (so it reads Callable, Optional). Add `Lambda` to the existing import block from monai.transforms.utility.array. array.py already imports `Callable`.
- Format with Black, line length 120 (pyproject.toml); flake8 max-line-length 120.

## Module architecture
- monai/transforms/utility/array.py: append class `Lambda` at end of file, after `SimulateDelay`.
- monai/transforms/utility/dictionary.py: append class `Lambdad` after the last existing class (`ConcatItemsd`), before the alias block.
- dictionary.py alias block: after the `ConcatItemsD` line, add the two aliases `LambdaD` (short) and `LambdaDict` (long) for `Lambdad`, in the same chained format as the existing lines.
- Exports: utility modules define no `__all__`, so the star imports in monai/transforms/__init__.py export both classes. Do not edit `__init__.py`.
- No new dependencies.

## Documentation
- `Lambda` docstring: summary `Apply a user-defined lambda as a transform.`; example with a NumPy array of shape (10, 2, 2) and `func` keeping the first 4 along axis 0, printing shape (4, 2, 2); Args entry `func: Lambda/function to be applied.`
- Docstring examples use NumPy arrays only, never Python lists (list slicing and `*` behave differently).
- `Lambdad` docstring: summary `Dictionary-based wrapper of :py:class:`monai.transforms.Lambda``; example with dict keys `image` (zeros, shape (10, 2, 2)) and `label` (ones, same shape), `Lambdad` on key `label` with the same slicing func, printing shape (4, 2, 2); Args: `keys: keys of the corresponding items to be transformed.` followed by `See also: :py:class:`monai.transforms.compose.MapTransform``; `func: Lambda/function to be applied.`
- docs/source/transforms.rst, Vanilla Transforms section: add a `Lambda` entry immediately before the `SplitChannel` entry. Heading text is `` `Lambda` ``, underlined with tildes of the same length as the heading including backticks; autoclass entry with members and special-members `__call__`, same format as neighbors.
- docs/source/transforms.rst, Dictionary-based Transforms section: add a `Lambdad` entry after the last existing entry, before the `Transform Adaptors` heading, same format as neighbors (underline length 9 tildes).

## Test requirements
- tests/test_lambda.py: class `TestLambda`, subclass of `NumpyImageTestCase2D` from tests.utils; input is `self.imt`. `test_lambda_identity`: identity function; `Lambda(func=...)` output allclose to `func(img)`. `test_lambda_slicing`: func keeps indices 0 to 5 on axis 2 and reverses axis 3 with step 2; allclose to `func(img)`.
- tests/test_lambdad.py: class `TestLambdad`, subclass of `NumpyImageTestCase2D`; data dict with key `img` set to `self.imt`. `test_lambdad_identity` and `test_lambdad_slicing`: construct `Lambdad` with `keys=data.keys()` and `func=`; assert allclose between the expected function output on `data["img"]` and the result's `img` value.
- Use NumPy array inputs only; do not add tests with Python list inputs or asserting list outputs.
- Add only these four test methods. Do not edit or delete existing tests.
- New test files use the Apache 2.0 license header with `Copyright 2020 MONAI Consortium`, copied from an existing test file.
