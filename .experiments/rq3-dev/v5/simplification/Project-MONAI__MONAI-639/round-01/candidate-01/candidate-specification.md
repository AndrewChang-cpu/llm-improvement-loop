Lambda (array) and Lambdad (dictionary) utility transforms

## API contracts
- `Lambda` in monai/transforms/utility/array.py; subclass of `Transform`. Constructor takes one required parameter `func` (Callable, no default), stored as attribute `func`; return annotation `None`; keyword `func` accepted. A non-callable `func` fails a plain assert statement with message `func must be callable` (AssertionError).
- `Lambda` call takes one argument `img` and returns `func` applied to `img`, with no copy, type check, or extra arguments.
- `Lambdad` in monai/transforms/utility/dictionary.py; subclass of `MapTransform`. Constructor parameters in order: `keys` (KeysCollection, required) and `func` (Callable, required, no default); return annotation `None`.
- `Lambdad` constructor first runs the MapTransform base constructor with `keys`, inheriting its checks (empty keys: ValueError `keys unspecified`; non-hashable key: ValueError). It then builds a `Lambda` from `func`, stored as attribute `lambd`. A non-callable `func` raises AssertionError from `Lambda`.
- `Lambdad` call takes one argument `data` and returns a shallow dict copy in which each key in `self.keys` holds `lambd` applied to its value. Unlisted keys are unchanged; the input is not mutated. Every keys form MapTransform accepts works, including a dict keys view.
- `func` is always one callable, never split, iterated, or tuple-wrapped. A list or tuple fails the callable check.

## Implementation constraints
- `Lambda` extends `Transform` directly. `Lambdad` extends `MapTransform` and delegates per-key work to `lambd`; no duplicate call logic.
- Perform the callable check with the assert statement, not a raise. Do not apply ensure_tuple_rep or any sequence helper to `func`.
- Annotate `func` as Callable in both classes and `keys` as KeysCollection in `Lambdad`.
- dictionary.py imports: add `Callable` to the existing typing import that includes `Optional`; add `Lambda` to the existing parenthesized import from monai.transforms.utility.array. No other import changes.
- dictionary.py edits are insert-only. Do not rewrite, re-space, or reformat existing lines, including the alias lines from `IdentityD = IdentityDict = Identityd` through `ConcatItemsD = ConcatItemsDict = ConcatItemsd`. Do not run a formatter.
- Black and flake8 use line length 120 (pyproject.toml, setup.cfg); flake8 ignore list is unchanged, so E225 and W391 apply.
- Each modified or new file ends with its last code line followed by exactly one newline, with no blank line after it.
- Add no new dependencies.

## Module architecture
- monai/transforms/utility/array.py: append `Lambda` at end of file, after `SimulateDelay`.
- monai/transforms/utility/dictionary.py: insert `Lambdad` after the `ConcatItemsd` class, directly above the `IdentityD = IdentityDict = Identityd` anchor line, which is not edited.
- dictionary.py: append the chained alias `LambdaD = LambdaDict = Lambdad` as the final line.
- Utility modules define no `__all__`, so star imports export the new names. Do not edit monai/transforms/__init__.py.

## Documentation
- `Lambda` docstring: summary `Apply a user-defined lambda as a transform.`; `.. code-block:: python` with `:emphasize-lines: 2`; NumPy example on shape (10, 2, 2) keeping the first 4 along axis 0, printed shape (4, 2, 2). Args: `func: Lambda/function to be applied.`
- `Lambdad` docstring (Args belong here, not in `__init__`): summary `Dictionary-based wrapper of :py:class:`monai.transforms.Lambda``; `.. code-block:: python` with `:emphasize-lines: 2`; example with keys `image` and `label` of shape (10, 2, 2), applying the same slicing to `label` and printing shape (4, 2, 2). Args: `keys: keys of the corresponding items to be transformed.` followed by indented `See also: :py:class:`monai.transforms.compose.MapTransform``; `func: Lambda/function to be applied.`
- Docstring examples use NumPy arrays only.
- docs/source/transforms.rst, Vanilla Transforms: `Lambda` entry immediately before `SplitChannel`; heading `` `Lambda` `` underlined with 8 tildes; autoclass with `:members:` and `:special-members: __call__`.
- docs/source/transforms.rst, Dictionary-based Transforms: `Lambdad` entry after the last existing entry, before `Transform Adaptors`; heading underlined with 9 tildes.

## Test requirements
- tests/test_lambda.py (new): class `TestLambda(NumpyImageTestCase2D)` from tests.utils; tests read `self.imt` directly; no setUp override.
  - `test_lambda_identity`: identity function; allclose between the function applied to the image and the Lambda result.
  - `test_lambda_slicing`: slice axis 2 with start 0, exclusive stop 6, step 1, and axis 3 with start and stop omitted, step -2; allclose as above.
- tests/test_lambdad.py (new): class `TestLambdad(NumpyImageTestCase2D)`; no setUp override. Methods named exactly `test_lambdad_identity` and `test_lambdad_slicing`.
  - Each test: `img` is `self.imt`; `Lambdad` with keys set to a dict's keys view, where the dict holds `img` under key `img`; func is the same identity or slicing function; allclose between the function applied to `img` and the result's `img` entry.
- In every test, define each func as a named inner function (`identity_func`, `slice_func`) passed by name; no lambda assignments and no `noqa` comments.
- NumPy array inputs only; no list inputs or list-output assertions.
- Add only these four test methods; do not edit or delete existing tests.
- Each new test file: Apache 2.0 header with `Copyright 2020 MONAI Consortium`; `unittest.main()` guard.
