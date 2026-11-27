Lambda and Lambdad transforms

## API contracts
- `Lambda` (monai/transforms/utility/array.py): subclasses `Transform`; one parameter `func`, typed `Callable`, no default.
- `Lambda` constructor: a non-callable `func` raises `AssertionError` with message "func must be callable".
- `Lambda` call: takes one argument `img` and returns `func(img)` unchanged, with no copy or extra validation.
- `Lambdad` (monai/transforms/utility/dictionary.py): subclasses `MapTransform`; parameters `keys` (KeysCollection), then `func` (Callable), no defaults.
- `Lambdad` constructor: passes `keys` to `MapTransform` and wraps `func` in one `Lambda` stored as attribute `lambd`.
- `Lambdad` call: shallow-copies the input dict, applies that `Lambda` to each key in `keys` order, and returns the copy.
- `func` is one callable applied to every key. Sequences of callables fail the callable check.
- A callable that is also iterable (for example, one defining `__iter__`) is applied whole, never split.

## Implementation constraints
- `Lambdad` must not use `ensure_tuple_rep` or sequence detection, since both split iterable callables.
- `Lambdad` does no validation of `func`; the `Lambda` constructor raises.
- In dictionary.py, add `Callable` to the existing `typing` import and `Lambda` to the array import list.
- Follow flake8 with max-line-length 120; E731 (lambda assignment) is enforced.
- Do not change existing transforms, aliases, or exports.

## Module architecture
- array.py: add `Lambda` as the last class, after `SimulateDelay`.
- dictionary.py: add `Lambdad` after `ConcatItemsd`, before the alias block.
- dictionary.py: append `LambdaD = LambdaDict = Lambdad` as the final line.
- Utility modules define no `__all__`; star imports export both classes automatically.

## Documentation
- `Lambda` docstring: one-line summary, a numpy example slicing a `(10, 2, 2)` array to `(4, 2, 2)`, and Args `func`.
- `Lambdad` docstring: "Dictionary-based wrapper of `Lambda`", an example with key `label` and the same result, and Args `keys` and `func`.
- Describe numpy array input only; do not mention list inputs or outputs.
- docs/source/transforms.rst: add `Lambda` after `SimulateDelay` (Vanilla Transforms) and `Lambdad` after `ConcatItemsd` (Dictionary-based Transforms).
- Entries follow neighbors: backticked name heading, tilde underline, autoclass with `:members:` and `:special-members: __call__`.

## Test requirements
- tests/test_lambda.py: class `TestLambda(NumpyImageTestCase2D)` using `self.imt`, with tests `test_lambda_identity` and `test_lambda_slicing`.
- tests/test_lambdad.py: class `TestLambdad(NumpyImageTestCase2D)` using `self.imt` under key `img`, with tests `test_lambdad_identity` and `test_lambdad_slicing`.
- Define each test callable as a nested `def` inside its test method; never assign a lambda to a name.
- Identity and slicing tests compare output with direct function application via `np.allclose`; slicing uses `x[:, :, :6, ::-2]`.
- Add a `Lambdad` test where `func` is a callable class defining `__iter__`; it must be applied whole to each key.
- Add a `Lambda` test asserting `AssertionError` for a non-callable `func`.
- New test files use the Apache-2.0 "Copyright 2020 MONAI Consortium" header and the `unittest.main()` guard.
