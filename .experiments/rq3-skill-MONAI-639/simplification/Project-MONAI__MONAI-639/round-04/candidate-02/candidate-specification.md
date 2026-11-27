## Goals
Add vanilla `Lambda` and dictionary-based `Lambdad` transforms, each applying a user-supplied callable.

## Module architecture
- `monai/transforms/utility/array.py`: add `Lambda` at the end, after `SimulateDelay`. `Callable` is already imported.
- `monai/transforms/utility/dictionary.py`: add `Callable` to the typing import; add `Lambda` to the array import list after `Identity`; add `Lambdad` after `ConcatItemsd`, before the aliases; add alias line `LambdaD`, `LambdaDict`, `Lambdad` as the last line.
- `monai/transforms/__init__.py`: no edit.

## Implementation constraints
- `Lambdad` wraps a `Lambda` built from `func`; it must not reimplement the call.
- Pass `func` directly. Add no sequence helpers, per-key function lists, or validation beyond what is specified.
- Annotate `func` as `Callable` in both constructors and `keys` as `KeysCollection` in `Lambdad`. Constructors return `None`; `__call__` methods stay unannotated, as in sibling classes.
- Change no existing class, value, or output. Add no dependencies.

## API contracts
- `Lambda`: subclass of `Transform`. The constructor takes one required parameter `func` and stores it as attribute `func`. If `func` is not callable, raise `AssertionError` via an assert statement with message exactly `func must be callable`. Perform no arity checks; never raise `TypeError`.
- `Lambda.__call__(img)`: returns `func(img)` unconverted.
- `Lambdad`: subclass of `MapTransform`. The constructor takes `keys`, passed to the base constructor, and one callable `func`; lists or tuples are unsupported. It immediately builds and stores attribute `lambd`, a `Lambda` built from `func`, so an invalid `func` fails at construction.
- `Lambdad.__call__(data)`: returns a new dict copy of `data` where each value under a key in `keys` is replaced by `lambd` applied to it; other entries are unchanged and the input is not modified.

## Documentation
- `Lambda` docstring: one-paragraph summary; NumPy-only example with a `Lambda` whose `func` keeps the first 4 entries of an all-ones (10, 2, 2) array along axis 0, printing shape (4, 2, 2). Args: `func`, "Lambda/function to be applied."
- `Lambdad` docstring: summary; example applying a slice to `label` in a dict holding `image` and `label`, printing shape (4, 2, 2). Args: `keys` (with a "See also" reference to `MapTransform`) and `func`.
- `docs/source/transforms.rst`: add `Lambda` under "Vanilla Transforms" after `SimulateDelay`, and `Lambdad` under "Dictionary-based Transforms" after `ConcatItemsd`, matching neighbors (`autoclass`, `:members:`, `:special-members: __call__`).
- Add no CHANGELOG entry.

## Test requirements
- `tests/test_lambda.py`: `TestLambda` subclasses `NumpyImageTestCase2D` from `tests.utils`, imports `Lambda` from `monai.transforms.utility.array`, and uses `self.imt` as input. `test_lambda_identity` uses the identity function; `test_lambda_slicing` uses a function returning `x[:, :, :6, ::-2]`. Each compares its output with the direct output under `np.allclose`.
- `tests/test_lambdad.py`: `TestLambdad` subclasses `NumpyImageTestCase2D`, imports `Lambdad` from `monai.transforms.utility.dictionary`. `test_lambdad_identity` and `test_lambdad_slicing` use a dict with `img` set to `self.imt`, `keys` set to the dict's keys, and the identity or slicing function respectively. Each compares `img` as above.
- Do not edit or delete existing tests.

## Behavioral acceptance criteria
- A callable that is also iterable, such as `torch.nn.Sequential`, passed to `Lambdad` is applied whole to each listed value, never split per child.
- After `Lambdad` runs, the input dict's values and the values under unlisted keys are unchanged.
- `LambdaD` and `LambdaDict` resolve to the `Lambdad` class from `monai.transforms`.
