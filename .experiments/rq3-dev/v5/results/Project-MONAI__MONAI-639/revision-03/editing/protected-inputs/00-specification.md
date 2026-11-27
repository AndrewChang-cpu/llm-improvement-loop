Lambda (array) and Lambdad (dictionary) utility transforms

## API contracts
- `Lambda` in monai/transforms/utility/array.py; subclass of `Transform`. Constructor takes one required parameter `func` (type Callable, no default), stored as attribute `func`; return annotation `None`; keyword `func` accepted. Non-callable `func` fails an assert statement with message `func must be callable` (AssertionError).
- `Lambda` call: one argument `img`; returns the result of calling `func` on `img`; no copy, no type check, no extra arguments.
- `Lambdad` in monai/transforms/utility/dictionary.py; subclass of `MapTransform`. Constructor parameters in order: `keys` (type KeysCollection, required), `func` (type Callable, required, no default). Return annotation `None` is required on this constructor, even though sibling Xd constructors in dictionary.py omit it; do not follow the sibling pattern here.
- `Lambdad` constructor: calls the MapTransform base constructor with `keys`, inheriting its checks (empty keys: ValueError `keys unspecified`; non-hashable key: ValueError). Then stores a `Lambda` built from `func` as attribute `lambd`. Non-callable `func` raises AssertionError from `Lambda`.
- `Lambdad` call: one argument `data`; shallow copy of the mapping; replaces the value of each key in `self.keys` with `lambd` applied to that value; returns the copy. Unlisted keys unchanged; input mapping not mutated. Accepts any iterable MapTransform accepts, including a dict keys view.
- `func` is always one callable. Sequences of callables are not accepted or split. A callable that is also iterable (e.g. torch nn.Sequential) is applied whole to each value.

## Implementation constraints
- `Lambda` extends `Transform` directly; `Lambdad` extends `MapTransform` and delegates per-value work to `lambd`; no duplicate call logic.
- Callable check is an assert statement, not a raise. Do not split `func` with ensure_tuple_rep or any sequence helper.
- Annotate `func` as Callable in both classes; annotate `keys` as KeysCollection in `Lambdad`.
- dictionary.py: add `Callable` to the existing typing import that already brings in `Optional`; add `Lambda` to the existing parenthesized import list from monai.transforms.utility.array.
- Black and flake8, line length 120 (pyproject.toml, setup.cfg).
- No new dependencies.

## Module architecture
- monai/transforms/utility/array.py: append `Lambda` at end of file, after `SimulateDelay`.
- monai/transforms/utility/dictionary.py: insert `Lambdad` after `ConcatItemsd` and before the `IdentityD = IdentityDict = Identityd` alias block.
- dictionary.py: one chained alias line binding `LambdaD` and `LambdaDict` to `Lambdad`, as the last line of the file after the `ConcatItemsD` alias line. It must follow the `Lambdad` class; defined earlier it fails at import.
- Exports: utility modules define no `__all__`; star imports in monai/transforms/__init__.py export both classes. Do not edit `__init__.py`.

## Documentation
- `Lambda` class docstring: summary `Apply a user-defined lambda as a transform.`; python code-block with `:emphasize-lines: 2`; NumPy example with array shape (10, 2, 2) and a func keeping the first 4 along axis 0, printed shape (4, 2, 2). Args: `func: Lambda/function to be applied.`
- `Lambdad` class docstring: summary `Dictionary-based wrapper of :py:class:`monai.transforms.Lambda``; python code-block with `:emphasize-lines: 2`; example: dict with key `image` (np.zeros, shape (10, 2, 2)) and key `label` (np.ones, same shape), Lambdad with keys `'label'` and the same slicing func, printed label shape (4, 2, 2). Args: `keys: keys of the corresponding items to be transformed.`, then `See also: :py:class:`monai.transforms.compose.MapTransform``; `func: Lambda/function to be applied.`
- Docstring examples use NumPy arrays only.
- docs/source/transforms.rst, Vanilla Transforms: `Lambda` entry immediately before the `SplitChannel` entry; heading `` `Lambda` `` underlined with 8 tildes; autoclass with members and special-members `__call__`; same format as neighbors.
- docs/source/transforms.rst, Dictionary-based Transforms: `Lambdad` entry after the last existing entry, before the `Transform Adaptors` heading; heading `` `Lambdad` `` underlined with 9 tildes; same format as neighbors.

## Test requirements
- tests/test_lambda.py (new): class `TestLambda`, subclass of `NumpyImageTestCase2D` (tests.utils); input `self.imt`. `test_lambda_identity`: identity function; `Lambda` output allclose to the function applied directly. `test_lambda_slicing`: func slices axis 2 with start 0 and exclusive stop 6 (indices 0 through 5), step 1, and slices axis 3 with start and stop omitted and step -2; output allclose to the function applied directly.
- tests/test_lambdad.py (new): class `TestLambdad`, subclass of `NumpyImageTestCase2D`; data dict with key `img` set to `self.imt`. `test_lambdad_identity` and `test_lambdad_slicing`: construct `Lambdad` with keys as the data dict's keys view and the same funcs as the Lambda tests; assert allclose between the func applied to the `img` value and the `img` value of the result.
- NumPy array inputs only; no Python list inputs and no list-output assertions.
- Add only these four test methods. Do not edit or delete existing tests.
- New test files: Apache 2.0 header with `Copyright 2020 MONAI Consortium`; `unittest.main()` guard.
