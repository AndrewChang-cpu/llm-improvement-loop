Lambda and Lambdad transforms

## API contracts
- Lambda: constructor takes one required parameter `func`, annotated `Callable`, no default; stores it as attribute `func`.
- Lambda with non-callable `func`: raises AssertionError via an assert statement, message "func must be callable".
- Lambda.__call__(img): returns the result of `func(img)`; no copy, no type check.
- Lambdad: constructor takes `keys` (KeysCollection) and `func` (Callable); both required, no defaults.
- Lambdad stores one Lambda built from `func` in attribute `lambd`.
- `func` is always one callable. Never split per key by iterability; per-key fan-out comes only from `keys`.
- Callable-iterable `func` (e.g. torch nn.Sequential) is applied whole to each key.
- Do not use ensure_tuple_rep for `func`.
- Lambdad with non-callable `func`: AssertionError from the Lambda constructor.
- Lambdad.__call__(data): returns a shallow copy of `data`; each key in `self.keys` set to `lambd(value)`; input dict unchanged.
- Missing key in `data`: KeyError from dict lookup; no check added.
- Empty keys: ValueError "keys unspecified" from MapTransform; raised before the `func` check.
- Aliases: LambdaD and LambdaDict both name Lambdad.

## Workflows
1. Lambdad constructor: call MapTransform init with `keys` first, then build the Lambda from `func`.
2. Lambdad call: copy input, then apply `lambd` to each key in `self.keys` in order.
3. Lambda call: applies `func` to the whole input; no key logic.

## Implementation constraints
- Lambda subclasses Transform; no `__init__` super call.
- Lambdad subclasses MapTransform; calls `super().__init__(keys)`.
- Lambdad delegates per-item work to the Lambda attribute `lambd`; do not reimplement callable logic.
- array.py: no new imports; `Callable` already imported.
- dictionary.py: add `Callable` to the existing typing import line.
- dictionary.py: add `Lambda` to the existing `monai.transforms.utility.array` import block, after `Identity`.
- No new dependencies. No optional arguments, call-time overrides, or `None` default on Lambda.
- Format with black, line length 120 (pyproject.toml); flake8 max-line-length 120.

## Module architecture
- monai/transforms/utility/array.py: append class Lambda at end of file, after SimulateDelay.
- monai/transforms/utility/dictionary.py: append class Lambdad after ConcatItemsd, before the alias block.
- monai/transforms/utility/dictionary.py alias block: append `LambdaD = LambdaDict = Lambdad` after the `ConcatItemsD` line.
- monai/transforms/__init__.py: no edit; utility modules define no `__all__`, so star imports export both names.

## Documentation
- Lambda docstring: summary "Apply a user-defined lambda as a transform."; example input is a numpy array of shape (10, 2, 2); func slices the first 4 along axis 0; documents output shape (4, 2, 2). Args: `func: Lambda/function to be applied.`
- Lambdad docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; example dict with `image` and `label` numpy arrays of shape (10, 2, 2); Lambdad on key `label`, func slices first 4 along axis 0; documents output shape (4, 2, 2).
- Lambdad Args: `keys: keys of the corresponding items to be transformed.` with "See also: :py:class:`monai.transforms.compose.MapTransform`"; `func: Lambda/function to be applied.`
- docs/source/transforms.rst, Vanilla Transforms: insert `Lambda` entry before the `SplitChannel` entry; underline of 8 tildes; autoclass Lambda, :members:, :special-members: __call__.
- docs/source/transforms.rst, Dictionary-based Transforms: insert `Lambdad` entry after the `ConcatItemsd` entry, before the blank lines preceding "Transform Adaptors"; underline of 9 tildes; same format as neighbors.

## Test requirements
- tests/test_lambda.py: class TestLambda(NumpyImageTestCase2D) from tests.utils; Apache header "Copyright 2020 MONAI Consortium" as neighbors.
- test_lambda_identity: identity function; Lambda(func=identity) output allclose to identity applied to self.imt.
- test_lambda_slicing: func returns x[:, :, :6, ::-2]; output allclose to func applied to self.imt.
- tests/test_lambdad.py: class TestLambdad(NumpyImageTestCase2D); same header.
- test_lambdad_identity: data {"img": self.imt}; keys=data.keys(); identity func; output["img"] allclose to func applied to self.imt.
- test_lambdad_slicing: keys=data.keys(); slicing func as above; output["img"] allclose.
- No other tests; no list-of-callables tests; no existing tests changed.
