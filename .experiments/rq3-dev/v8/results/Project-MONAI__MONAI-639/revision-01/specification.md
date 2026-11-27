# Lambda and Lambdad transforms

Add a vanilla `Lambda` transform and its dictionary wrapper `Lambdad`, which apply one user callable to an input array or to listed dictionary keys.

## API contracts
- `Lambda`: subclass of `Transform` in `monai/transforms/utility/array.py`. One parameter `func`, type `Callable`, no default; stored as attribute `func`.
- `Lambda` constructor: non-callable `func` fails an assert statement, raising `AssertionError` with message `func must be callable`. No explicit raise.
- `Lambda.__call__(img)`: returns the result of `func` applied to `img`, unchanged; no other processing.
- `Lambdad`: subclass of `MapTransform` in `monai/transforms/utility/dictionary.py`. Parameters in order: `keys` (type `KeysCollection`), `func` (type `Callable`); no defaults.
- `Lambdad` constructor: passes `keys` to the `MapTransform` constructor; wraps `func` in one `Lambda`; performs no callable check itself.
- `Lambdad.__call__(data)`: returns a shallow copy of the input mapping; each listed key, in key order, gets `func` applied to its value; other keys untouched; input unmodified.
- `func` is always one callable applied whole to every key. Accept no lists or sequences of callables and never split per key. Iterable callables, such as torch `nn.Sequential`, are applied whole.

## Module architecture
- Append `Lambda` at the end of `monai/transforms/utility/array.py`, after `SimulateDelay`.
- Append `Lambdad` at the end of `monai/transforms/utility/dictionary.py`, after `ConcatItemsd` and before the alias block.
- `Lambdad` composes a `Lambda` instance; dictionary.py imports `Lambda` from `monai.transforms.utility.array`, never the reverse.
- Append the alias line `LambdaD = LambdaDict = Lambdad` as the last line of the alias block at the end of dictionary.py.
- Utility modules define no `__all__`; the existing star imports export `Lambda` and `Lambdad`.

## Implementation constraints
- `Lambdad` must not use `ensure_tuple_rep` or any helper that splits a value by iterability.
- Annotate `func: Callable` in `Lambda` and `Lambdad`; annotate `keys: KeysCollection` in `Lambdad`.
- In dictionary.py, add `Callable` after `Optional` on the existing typing import line.
- In dictionary.py, add `Lambda` to the existing `monai.transforms.utility.array` import block, after `Identity`.
- Format with Black at line length 120; flake8 max-line-length is 120.
- Modify no existing class, function, or alias line.

## Documentation
- `Lambda` docstring: summary `Apply a user-defined lambda as a transform.`; Args entry `func: Lambda/function to be applied.`
- `Lambda` docstring example: numpy array of shape (10, 2, 2); Lambda keeps the first 4 entries of axis 0; prints shape (4, 2, 2). Use numpy input only; never document list input or list output.
- `Lambdad` docstring: summary `Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`.`; Args `keys` with `See also: :py:class:`monai.transforms.compose.MapTransform``; Args `func: Lambda/function to be applied.`
- `Lambdad` docstring example: dict with `image` and `label` numpy arrays of shape (10, 2, 2), zeros and ones; Lambdad on `label` keeps the first 4 entries of axis 0; prints shape (4, 2, 2).
- docs/source/transforms.rst: `Lambda` entry in the Vanilla Transforms section, before the `SplitChannel` entry. `Lambdad` entry in the Dictionary-based Transforms section, after `ConcatItemsd`, before the Transform Adaptors heading.
- Each entry in the same format as its neighbors: backticked name heading, tilde underline of equal length, autoclass with `:members:` and `:special-members: __call__`.

## Test requirements
- `tests/test_lambda.py`: class `TestLambda` subclassing `NumpyImageTestCase2D` from `tests.utils`; input `self.imt`.
  - `test_lambda_identity`: identity func; assertTrue of np.allclose between func(img) and the Lambda output on img.
  - `test_lambda_slicing`: func keeps the first 6 entries of axis 2 and reverses axis 3 with step 2; same assertion.
- `tests/test_lambdad.py`: class `TestLambdad`, same base; data dict with key `img` set to `self.imt`.
  - `test_lambdad_identity`: Lambdad over `data.keys()` with identity func; transformed `img` allclose to func applied to `img`.
  - `test_lambdad_slicing`: same as identity with the slicing func.
- Use numpy input only; no Python lists as test inputs.
- License header same as tests/test_identityd.py; Black line length 120.
- Add no other tests; leave existing tests unchanged.
