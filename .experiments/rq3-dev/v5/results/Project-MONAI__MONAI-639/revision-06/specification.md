Lambda (array) and Lambdad (dictionary) utility transforms

## API contracts
- `Lambda` in monai/transforms/utility/array.py; subclass of `Transform`. Constructor: one required parameter `func` (type Callable, no default), stored as attribute `func`; return annotation `None`; keyword `func` accepted. Non-callable `func` fails a plain assert statement with message `func must be callable` (raises AssertionError).
- `Lambda` call: one argument `img`; returns the result of applying `func` to `img`; no copy, no type check, no extra arguments.
- `Lambdad` in monai/transforms/utility/dictionary.py; subclass of `MapTransform`. Constructor parameters in order: `keys` (KeysCollection, required), `func` (Callable, required, no default); return annotation `None`.
- `Lambdad` constructor: first runs the MapTransform base constructor with `keys`, inheriting its checks (empty keys: ValueError `keys unspecified`; non-hashable key: ValueError). Then builds a `Lambda` from `func` and stores it as attribute `lambd`. Non-callable `func` raises AssertionError from `Lambda`.
- `Lambdad` call: one argument `data`; returns a shallow dict copy of `data`; for each key in `self.keys`, replaces that entry's value with `lambd` applied to the value. Unlisted keys unchanged; input not mutated. Accepts every keys form MapTransform accepts, including a dict keys view.
- `func` is always one callable: never split, iterated, or tuple-wrapped; a callable that is also iterable is applied whole. A list or tuple fails the callable check.

## Implementation constraints
- `Lambda` extends `Transform` directly. `Lambdad` extends `MapTransform` and delegates per-key work to `lambd`; no duplicate call logic.
- Callable check is the assert statement, not a raise. Do not use ensure_tuple_rep or any sequence helper on `func`.
- Annotate `func` as Callable in both classes; `keys` as KeysCollection in `Lambdad`.
- dictionary.py imports: add `Callable` to the existing typing import line that already imports `Optional`; add `Lambda` to the existing parenthesized import from monai.transforms.utility.array. No other import changes.
- dictionary.py edits are insert-only. No existing line is rewritten, re-spaced, or reformatted, including every alias line from `IdentityD = IdentityDict = Identityd` through `ConcatItemsD = ConcatItemsDict = ConcatItemsd`; keep the spaces around each `=` as in the base file. Do not run a formatter over existing lines.
- Black, line length 120 (pyproject.toml). flake8 (setup.cfg) selects E and W with max-line-length 120; its existing ignore list is unchanged, so E225 (spaces around `=`) and W391 (blank line at end of file) apply.
- Each modified or new file ends with its last code line followed by exactly one newline and no blank line. array.py ends with the Lambda return line; dictionary.py ends with the LambdaD alias line.
- No new dependencies.

## Module architecture
- monai/transforms/utility/array.py: append `Lambda` at end of file, after `SimulateDelay`.
- monai/transforms/utility/dictionary.py: insert `Lambdad` after the `ConcatItemsd` class, directly above the `IdentityD = IdentityDict = Identityd` line. That line is an anchor only and is not edited.
- dictionary.py: append one chained alias line `LambdaD = LambdaDict = Lambdad` as the final line, after the `ConcatItemsD` alias line.
- Utility modules define no `__all__`; star imports in monai/transforms/__init__.py export both classes and the alias. Do not edit monai/transforms/__init__.py.

## Documentation
- `Lambda` class docstring: summary `Apply a user-defined lambda as a transform.`; `.. code-block:: python` with `:emphasize-lines: 2`; NumPy example on an array of shape (10, 2, 2) with a function keeping the first 4 along axis 0, printed shape (4, 2, 2). Args: `func: Lambda/function to be applied.`
- `Lambdad` class docstring (Args go here, not in `__init__`): summary `Dictionary-based wrapper of :py:class:`monai.transforms.Lambda``; `.. code-block:: python` with `:emphasize-lines: 2`; example: dict with key `image` (np.zeros, shape (10, 2, 2)) and key `label` (np.ones, same shape), `Lambdad` on key `'label'` with the same slicing function, printed label shape (4, 2, 2). Args: `keys: keys of the corresponding items to be transformed.` followed by indented `See also: :py:class:`monai.transforms.compose.MapTransform``; `func: Lambda/function to be applied.`
- Docstring examples use NumPy arrays only.
- docs/source/transforms.rst, Vanilla Transforms: `Lambda` entry immediately before the `SplitChannel` entry; heading `` `Lambda` `` underlined with 8 tildes; autoclass with `:members:` and `:special-members: __call__`; same format as neighbors.
- docs/source/transforms.rst, Dictionary-based Transforms: `Lambdad` entry after the last existing entry, before the `Transform Adaptors` heading; heading `` `Lambdad` `` underlined with 9 tildes; same format as neighbors.

## Test requirements
- tests/test_lambda.py (new): class `TestLambda(NumpyImageTestCase2D)` from tests.utils; each test reads `self.imt` directly; no setUp override.
  - `test_lambda_identity`: identity function; allclose between the function applied to the image and the Lambda result on the same image.
  - `test_lambda_slicing`: function slices axis 2 with start 0, exclusive stop 6, step 1, and axis 3 with start and stop omitted, step -2; allclose as above.
- tests/test_lambdad.py (new): class `TestLambdad(NumpyImageTestCase2D)`; no setUp override. Test methods named exactly `test_lambdad_identity` and `test_lambdad_slicing`; do not reuse `test_lambda_*` names.
  - In each test: `img` is `self.imt`; a dict with key `img` holding `img`; construct `Lambdad` with keys set to the dict's keys view and func set to the same identity or slicing function; allclose between the function applied to `img` and the `img` entry of the result.
- In every test, define each func as a named inner function (`identity_func`, `slice_func`) and pass it by name; no lambda assignments and no `noqa` comments.
- NumPy array inputs only; no list inputs and no list-output assertions.
- Add only these four test methods; do not edit or delete existing tests.
- Each new test file: Apache 2.0 header with `Copyright 2020 MONAI Consortium`; `unittest.main()` guard.
