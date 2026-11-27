Lambda and Lambdad transforms

## API contracts
- `Lambda` (monai/transforms/utility/array.py) subclasses `Transform` and takes one parameter `func` (`Callable`, no default).
- `Lambda` constructor raises `AssertionError` with message "func must be callable" when `func` is not callable.
- `Lambda` call takes one argument `img` and returns `func(img)` unchanged, with no copy or extra validation.
- `Lambdad` (monai/transforms/utility/dictionary.py) subclasses `MapTransform` and takes `keys` (KeysCollection), then `func` (Callable), no defaults.
- `Lambdad` constructor passes `keys` to `MapTransform` and wraps `func` in one `Lambda` stored as attribute `lambd`.
- `Lambdad` call shallow-copies the input dict, applies `lambd` to each key in `keys` order, and returns the copy.
- `func` is one callable applied to every key; sequences of callables fail the callable check.
- An iterable callable (for example, one defining `__iter__`) is applied whole, never split.

## Implementation constraints
- `Lambdad` must not use `ensure_tuple_rep` or sequence detection, since both split iterable callables.
- `Lambdad` does no validation of `func`; the `Lambda` constructor raises.
- dictionary.py: add `Callable` to the existing `typing` import and `Lambda` to the existing array import list.
- Follow flake8 with max line length 120; E731 (lambda assignment) is enforced.
- Do not change existing transforms, aliases, or exports.

## Module architecture
- array.py: add `Lambda` as the last class, after `SimulateDelay`.
- dictionary.py: add `Lambdad` after `ConcatItemsd`, before the alias block.
- dictionary.py: append `LambdaD = LambdaDict = Lambdad` as the final alias line, after `ConcatItemsD`.
- Utility modules define no `__all__`; star imports in monai/transforms/__init__.py export both classes.

## Documentation
- `Lambda` docstring: one-line summary, Args `func`, and an example slicing a `(10, 2, 2)` numpy array to shape `(4, 2, 2)`. Describe numpy input only.
- `Lambdad` docstring: "Dictionary-based wrapper of `Lambda`", Args `keys` (see MapTransform) and `func`, and an example using key `label` with the same shape result.
- docs/source/transforms.rst: add `Lambda` under Vanilla Transforms after `SimulateDelay`, and `Lambdad` under Dictionary-based Transforms after `ConcatItemsd`.
- Entries follow neighbors: backticked name heading, equal-length tilde underline, autoclass with `:members:` and `:special-members: __call__`.

## Test requirements
- tests/test_lambda.py: `TestLambda(NumpyImageTestCase2D)` using `self.imt`, with `test_lambda_identity` and `test_lambda_slicing`.
- tests/test_lambdad.py: `TestLambdad(NumpyImageTestCase2D)` using `self.imt` under key `img`, with `test_lambdad_identity` and `test_lambdad_slicing`.
- Define test callables as nested `def` functions; never assign a lambda to a name.
- Identity and slicing tests compare output with direct application (`np.allclose`); slicing uses `x[:, :, :6, ::-2]`.
- Add a `Lambdad` test with a callable class defining `__iter__`, applied whole to each key.
- Add a `Lambda` test asserting `AssertionError` for non-callable `func`.
- Use numpy arrays only. New test files carry the Apache-2.0 "Copyright 2020 MONAI Consortium" header and the `unittest.main()` guard.
