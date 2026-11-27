Lambda (array) and Lambdad (dictionary) utility transforms

## API contracts
- `Lambda` (monai/transforms/utility/array.py), subclass of `Transform`. Constructor: required parameter `func` (Callable, no default), stored as attribute `func`; return annotation `None`; keyword `func` accepted. Non-callable `func` fails a plain assert with message `func must be callable` (AssertionError).
- `Lambda` call: one argument `img`; returns `func(img)`. No copy, type check, or extra arguments.
- `Lambdad` (monai/transforms/utility/dictionary.py), subclass of `MapTransform`. Constructor parameters in order: `keys` (KeysCollection, required), `func` (Callable, required, no default); return annotation `None`.
- `Lambdad` constructor: first runs the MapTransform base constructor with `keys`, inheriting its checks (empty keys: ValueError `keys unspecified`; non-hashable key: ValueError). Then builds a `Lambda` from `func`, stored as attribute `lambd`; non-callable `func` raises AssertionError from `Lambda`.
- `Lambdad` call: one argument `data`; returns a shallow dict copy where each key in `self.keys` holds `lambd` applied to its value. Other keys unchanged; input not mutated. Accepts every keys form MapTransform accepts, including a dict keys view.
- `func` is always one callable: never split, iterated, or tuple-wrapped; a callable that is also iterable is applied whole. A list or tuple fails the callable check.

## Implementation constraints
- `Lambda` extends `Transform` directly. `Lambdad` extends `MapTransform` and delegates per-key work to `lambd`; no duplicate call logic.
- Check callability with an assert statement, not a raise. Do not use ensure_tuple_rep or any sequence helper on `func`.
- Annotate `func` as Callable in both classes; `keys` as KeysCollection in `Lambdad`.
- dictionary.py imports: add `Callable` to the existing typing import beside `Optional`; add `Lambda` to the existing parenthesized import from monai.transforms.utility.array. No other import changes.
- dictionary.py edits are insert-only. Do not rewrite, re-space, or reformat existing lines, including the alias lines from `IdentityD = IdentityDict = Identityd` through `ConcatItemsD = ConcatItemsDict = ConcatItemsd`; keep spaces around each `=`. Run no formatter over existing lines.
- Black, line length 120 (pyproject.toml). flake8 (setup.cfg) selects E and W at max-line-length 120 with its ignore list unchanged, so E225 and W391 apply.
- Each modified or new file ends with its last code line and exactly one newline, with no blank line.
- No new dependencies.

## Module architecture
- array.py: append `Lambda` at end of file, after `SimulateDelay`.
- dictionary.py: insert `Lambdad` after the `ConcatItemsd` class, directly above the `IdentityD = IdentityDict = Identityd` anchor line, which is not edited.
- dictionary.py: append `LambdaD = LambdaDict = Lambdad` as the final line, after the `ConcatItemsD` alias.
- Utility modules define no `__all__`; star imports in monai/transforms/__init__.py export both classes and the alias. Do not edit that file.

## Documentation
- `Lambda` docstring: summary `Apply a user-defined lambda as a transform.`; `.. code-block:: python` with `:emphasize-lines: 2`; NumPy example on shape (10, 2, 2) with a function keeping the first 4 along axis 0, printed shape (4, 2, 2). Args: `func: Lambda/function to be applied.`
- `Lambdad` docstring (Args here, not in `__init__`): summary `Dictionary-based wrapper of :py:class:`monai.transforms.Lambda``; `.. code-block:: python` with `:emphasize-lines: 2`; example with keys `image` and `label` (np.zeros and np.ones, shape (10, 2, 2)), `Lambdad` on `'label'` with the same slicing function, printed shape (4, 2, 2). Args: `keys: keys of the corresponding items to be transformed.`, indented `See also: :py:class:`monai.transforms.compose.MapTransform``, then `func: Lambda/function to be applied.`
- Docstring examples use NumPy arrays only.
- docs/source/transforms.rst, Vanilla Transforms: `Lambda` entry immediately before `SplitChannel`; heading `` `Lambda` `` underlined with 8 tildes; autoclass with `:members:` and `:special-members: __call__`, matching neighbors.
- docs/source/transforms.rst, Dictionary-based Transforms: `Lambdad` entry after the last entry, before `Transform Adaptors`; heading underlined with 9 tildes, matching neighbors.

## Test requirements
- tests/test_lambda.py (new): `TestLambda(NumpyImageTestCase2D)` from tests.utils; tests read `self.imt` directly; no setUp override.
  - `test_lambda_identity`: identity function; allclose between `func(image)` and the Lambda result.
  - `test_lambda_slicing`: slice axis 2 with start 0, exclusive stop 6, step 1; axis 3 with start and stop omitted, step -2; allclose as above.
- tests/test_lambdad.py (new): `TestLambdad(NumpyImageTestCase2D)`; no setUp override. Methods named exactly `test_lambdad_identity` and `test_lambdad_slicing`. Each uses `img = self.imt`, a dict `{'img': img}`, and `Lambdad` with keys set to the dict's keys view and the same func; allclose between `func(img)` and the `img` entry of the result.
- In every test, define funcs as named inner functions (`identity_func`, `slice_func`) passed by name; no lambda assignments or `noqa`.
- NumPy array inputs only; no list inputs or list-output assertions.
- Add only these four test methods; do not edit or delete existing tests.
- New test files: Apache 2.0 header with `Copyright 2020 MONAI Consortium`; `unittest.main()` guard.
