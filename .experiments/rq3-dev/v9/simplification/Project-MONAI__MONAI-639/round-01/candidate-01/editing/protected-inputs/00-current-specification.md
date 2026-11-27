Lambda and Lambdad: wrap a user callable as an array and a dictionary transform

## API contracts
- `Lambda`: subclass of `Transform`; one parameter `func: Callable`, no default; accepts keyword `func`.
- `Lambda.__call__(img)`: returns `func(img)` applied to the whole input; no key handling.
- Non-callable `func`: raises `AssertionError` with message `func must be callable`, checked at construction.
- `Lambdad`: subclass of `MapTransform`; parameters `keys: KeysCollection`, then `func: Callable`; keyword names `keys`, `func`.
- `func` is a single callable only; no sequence-of-callables form.
- A callable that is also iterable (for example torch `nn.Sequential`) is applied whole to each key.
- `Lambdad.__call__(data)`: returns a shallow copy of the input mapping with each listed key replaced; other keys unchanged; input not mutated.
- `keys` validation inherited from `MapTransform`; `keys` may be a dict keys view.

## Implementation constraints
- `Lambdad` builds one `Lambda` from `func`, stored as attribute `lambd`, and applies it per key.
- Do not use `ensure_tuple_rep` or any iterability test on `func`; `func` is never split.
- Call the `MapTransform` base initializer with `keys`; do not reimplement key checks.
- Use an assert statement for the callable check in `Lambda`; `Lambdad` inherits it through `Lambda`.
- Only new import: `Callable` from standard `typing`.

## Module architecture
- `monai/transforms/utility/array.py`: append `Lambda` at end of file, after `SimulateDelay`.
- `monai/transforms/utility/dictionary.py`: add `Callable` to the existing `typing` import line; add `Lambda` to the existing `monai.transforms.utility.array` import list after `Identity`.
- `monai/transforms/utility/dictionary.py`: add `Lambdad` after `ConcatItemsd`, before the alias block.
- `monai/transforms/utility/dictionary.py`: append `LambdaD = LambdaDict = Lambdad` as last alias line.
- `monai/transforms/__init__.py`: no change; utility modules define no `__all__`, so star imports export both classes.
- `docs/source/transforms.rst`: `Lambda` autoclass entry in Vanilla Transforms between `SimulateDelay` and `SplitChannel`; `Lambdad` entry as last entry of Dictionary-based Transforms. Same format as neighbors: name heading, tilde underline, `:members:` and `:special-members: __call__`.

## Documentation
- `Lambda` docstring: summary "Apply a user-defined lambda as a transform."; Args `func`: "Lambda/function to be applied."
- `Lambda` example: numpy array of shape (10, 2, 2); `func` keeps the first 4 along axis 0; printed shape (4, 2, 2). Use numpy, not lists.
- `Lambdad` docstring: "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; Args `keys`: "keys of the corresponding items to be transformed." plus "See also: :py:class:`monai.transforms.compose.MapTransform`"; Args `func`: same text as `Lambda`.
- `Lambdad` example: dict with `image` and `label` numpy arrays of shape (10, 2, 2); transform `label`; printed shape (4, 2, 2).
- No changelog entry.

## Test requirements
- `tests/test_lambda.py`: class `TestLambda` subclassing `NumpyImageTestCase2D`, using `self.imt`. `test_lambda_identity`: identity `func`; `np.allclose` against direct call. `test_lambda_slicing`: `func` takes all of axes 0-1, axis 2 up to 6, axis 3 with step -2; `np.allclose` against direct call.
- `tests/test_lambdad.py`: class `TestLambdad` subclassing `NumpyImageTestCase2D`. `test_lambdad_identity` and `test_lambdad_slicing`: data is a dict with key `img` set to `self.imt`; `keys` is the dict's keys view; compare with direct application.
- Test data and functions use numpy arrays only; no Python lists as data or in arithmetic.
- Apache license header as in existing test files.
- Do not modify existing tests.
