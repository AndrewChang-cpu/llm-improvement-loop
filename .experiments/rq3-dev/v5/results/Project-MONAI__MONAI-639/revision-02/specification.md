Lambda (array) and Lambdad (dictionary) utility transforms

## API contracts
- `Lambda` in monai/transforms/utility/array.py; subclass of `Transform`. Constructor: one required parameter `func` (type Callable, no default), stored as attribute `func`; return annotation `None`; keyword `func` accepted. Non-callable `func` fails an assert check with message `func must be callable`, raising AssertionError.
- `Lambda` call: one argument `img`; returns the result of calling `func` on `img`; no copy, no type check, no extra arguments.
- `Lambdad` in monai/transforms/utility/dictionary.py; subclass of `MapTransform`. Constructor parameters in order: `keys` (type KeysCollection, required), `func` (type Callable, required, no default); return annotation `None`.
- `Lambdad` constructor: calls the MapTransform base constructor with `keys` first, inheriting its checks: empty keys raise ValueError with message `keys unspecified`; non-hashable keys raise ValueError. Then creates a `Lambda` from `func`, stored as attribute `lambd`. Non-callable `func` raises AssertionError from `Lambda`.
- `Lambdad` call: one argument `data`; shallow copy of the mapping; replaces the value of each key in `self.keys` with `lambd` applied to that value; returns the copy. Unlisted keys unchanged; input mapping not mutated. Accepts any iterable that MapTransform accepts, including a dict keys view.
- `func` is always one callable. Sequences of callables are not accepted or split. A callable that is also iterable (for example a torch nn.Sequential) is applied whole to each value.

## Implementation constraints
- `Lambda` extends `Transform` directly; `Lambdad` extends `MapTransform` and delegates per-value work to its `lambd`; no duplicate call logic.
- Callable check uses an assert statement, not raise. Do not split `func` with ensure_tuple_rep or any sequence helper.
- Annotate `func` as Callable in both classes and `keys` as KeysCollection in `Lambdad`.
- dictionary.py: change the existing `from typing import Optional` line to `from typing import Optional, Callable`. Add `Lambda` to the existing parenthesized import from monai.transforms.utility.array.
- Black and flake8, line length 120 (pyproject.toml, setup.cfg).
- No new dependencies.

## Module architecture
- monai/transforms/utility/array.py: append class `Lambda` at end of file, after `SimulateDelay`.
- monai/transforms/utility/dictionary.py: insert class `Lambdad` after the `ConcatItemsd` class and before the alias block that starts with `IdentityD = IdentityDict = Identityd`.
- dictionary.py alias: add as the last line of the file, after the `ConcatItemsD` alias line, a single chained line binding `LambdaD` and `LambdaDict` to `Lambdad`. It executes at import, so it must follow the `Lambdad` class. Placing it before the class raises NameError and breaks `import monai.transforms`.
- Exports: utility modules define no `__all__`; the star imports in monai/transforms/__init__.py export both classes. Do not edit `__init__.py`.

## Documentation
- `Lambda` docstring: summary `Apply a user-defined lambda as a transform.`; python code-block with `:emphasize-lines: 2`; example uses a NumPy array of shape (10, 2, 2) and a func keeping the first 4 along axis 0, printing shape (4, 2, 2). Args: `func: Lambda/function to be applied.`
- `Lambdad` docstring: summary `Dictionary-based wrapper of :py:class:`monai.transforms.Lambda``; python code-block with `:emphasize-lines: 2`; example: dict with key `image` (np.zeros, shape (10, 2, 2)) and key `label` (np.ones, same shape); `Lambdad` with keys `'label'` and the same slicing func, printing the label shape (4, 2, 2). Args: `keys: keys of the corresponding items to be transformed.`, then `See also: :py:class:`monai.transforms.compose.MapTransform``; `func: Lambda/function to be applied.`
- Docstring examples use NumPy arrays only.
- docs/source/transforms.rst, Vanilla Transforms: insert a `Lambda` entry immediately before the `SplitChannel` entry. Heading `` `Lambda` `` underlined with 8 tildes; autoclass with members and special-members `__call__`, same format as neighbors.
- docs/source/transforms.rst, Dictionary-based Transforms: add a `Lambdad` entry after the last existing entry, before the `Transform Adaptors` heading. Heading `` `Lambdad` `` underlined with 9 tildes; same format as neighbors.

## Test requirements
- tests/test_lambda.py (new): class `TestLambda`, subclass of `NumpyImageTestCase2D` (tests.utils); input `self.imt`. `test_lambda_identity`: identity function; `Lambda` output allclose to the function applied to the input. `test_lambda_slicing`: func keeps indices 0 to 5 on axis 2 and reverses axis 3 with step 2; output allclose to the function applied directly.
- tests/test_lambdad.py (new): class `TestLambdad`, subclass of `NumpyImageTestCase2D`; data dict with key `img` set to `self.imt`. `test_lambdad_identity` and `test_lambdad_slicing`: construct `Lambdad` with keys given as the data dict's keys view and the func; assert allclose between the expected function output on the input `img` value and the `img` value of the result.
- NumPy array inputs only; no Python list inputs and no list-output assertions.
- Add only these four test methods. Do not edit or delete existing tests.
- New test files: Apache 2.0 header with `Copyright 2020 MONAI Consortium`; `unittest.main()` guard.
