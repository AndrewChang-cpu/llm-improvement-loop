Lambda and Lambdad transforms

## API contracts
- `Lambda` in monai/transforms/utility/array.py: subclass `Transform`; one parameter `func` annotated `Callable`, no default.
- `Lambda` constructor: non-callable `func` raises `AssertionError` with message "func must be callable".
- `Lambda` call: one argument `img`; returns `func(img)` unchanged; no copy, conversion, or extra validation.
- `Lambdad` in monai/transforms/utility/dictionary.py: subclass `MapTransform`; parameters `keys` (KeysCollection), then `func` (Callable), no defaults.
- `Lambdad` constructor: passes `keys` to `MapTransform`; wraps `func` in one `Lambda` stored as attribute `lambd` (not `func`).
- `Lambdad` call: shallow-copies the input dict; applies that one `Lambda` to each key in `keys` order; returns the copy.
- `func` is one callable applied to every key. Sequences of callables are not accepted (they fail the callable check).
- A callable that is also iterable (for example, defines `__iter__`) is applied whole, not split into parts.

## Implementation constraints
- `Lambdad` must not use `ensure_tuple_rep` or sequence detection; they split iterable callables.
- `Lambdad` performs no validation of `func`; the `Lambda` constructor raises.
- In dictionary.py, add `Callable` to the existing `typing` import and `Lambda` to the existing array import list.
- Code and tests follow flake8 with max-line-length 120; E731 (lambda assignment) is enforced.
- Do not change existing transforms, aliases, or exports.

## Module architecture
- array.py: add `Lambda` as the last class in the file, after `SimulateDelay`.
- dictionary.py: add `Lambdad` after the `ConcatItemsd` class, before the alias block.
- dictionary.py alias block: append `LambdaD = LambdaDict = Lambdad` after the `ConcatItemsD` alias line, as the final line.
- Utility modules define no `__all__`; the star imports in monai/transforms/__init__.py export both classes automatically.

## Documentation
- `Lambda` docstring: one-line summary; example applies a slice to a `(10, 2, 2)` numpy array giving shape `(4, 2, 2)`; Args `func`.
- `Lambda` and `Lambdad` docstrings show numpy array input only; do not state list input or output results.
- `Lambdad` docstring: "Dictionary-based wrapper of `Lambda`"; example uses key `label` with the same shape result; Args `keys` (see MapTransform) and `func`.
- docs/source/transforms.rst, Vanilla Transforms: insert `Lambda` entry after the `SimulateDelay` entry, before `SplitChannel`.
- docs/source/transforms.rst, Dictionary-based Transforms: insert `Lambdad` entry after the `ConcatItemsd` entry.
- Entry format: backticked name heading, tilde underline of equal length, autoclass with `:members:` and `:special-members: __call__`, as neighbors do.

## Test requirements
- tests/test_lambda.py: class `TestLambda(NumpyImageTestCase2D)` using `self.imt`; tests `test_lambda_identity` and `test_lambda_slicing`.
- tests/test_lambdad.py: class `TestLambdad(NumpyImageTestCase2D)` using `self.imt` under key `img`; tests `test_lambdad_identity` and `test_lambdad_slicing`.
- Define each test callable as a nested `def` inside its test method; never assign a lambda to a name.
- Identity and slicing tests compare the transform output with applying the function directly (`np.allclose`); slicing uses `x[:, :, :6, ::-2]`.
- Add: a `Lambdad` test where `func` is a callable class that also defines `__iter__`; it must be applied whole to each key.
- Add: a `Lambda` test asserting `AssertionError` for a non-callable `func`.
- Use numpy image arrays only; no list inputs or list-arithmetic expectations.
- New test files use the Apache-2.0 header "Copyright 2020 MONAI Consortium" as in neighboring test files, and the `unittest.main()` guard.
