# Lambda and Lambdad transforms

## API contracts
- Lambda is a class in monai/transforms/utility/array.py, subclassing Transform. Its constructor takes one parameter named func, annotated Callable, with no default. It stores func as attribute func and does not call a parent constructor.
- Lambda.__call__ takes one parameter named img and returns func applied to img, unchanged. It performs no copy, type check, or shape check.
- Lambdad is a class in monai/transforms/utility/dictionary.py, subclassing MapTransform. Its constructor takes two parameters in this order: keys, annotated KeysCollection, with no default; func, annotated Callable, with no default.
- func is exactly one callable. Do not accept lists or sequences of callables. Do not split a callable by iterability: a callable that is also iterable (for example a torch nn.Sequential) is applied whole.
- Lambdad constructor: passes keys to the MapTransform base constructor, then creates a Lambda from func and stores it as attribute lambd.
- Lambdad.__call__ takes one parameter named data and returns a new dict. It creates a shallow copy of data, then for each key in self.keys replaces the copied value with lambd applied to that value. Keys not listed are unchanged. The input dict is not mutated.
- Invalid func: when func is not callable, both Lambda and Lambdad raise AssertionError at construction, raised by an assert statement whose condition is the built-in callable check on func, with message text `func must be callable`. Do not raise TypeError or ValueError.

## Implementation constraints
- Key normalization and key validation come from the existing MapTransform base. Do not add per-key broadcasting of func, and do not call the ensure_tuple_rep helper for func.
- Lambdad delegates the per-key call to Lambda. Do not duplicate callable logic in Lambdad.
- Do not change existing classes, existing alias lines, or existing docstrings except as listed below.
- Enforced lint: flake8 is configured in setup.cfg with select B, C, E, F, N, P, T4, W, B9 and max-line-length 120. E731 is not ignored. runtests.sh runs flake8 over the whole repository, including tests/. Do not assign a lambda expression to a name anywhere.

## Module architecture
- monai/transforms/utility/array.py: append class Lambda at the end of the file, after SimulateDelay.
- monai/transforms/utility/dictionary.py: add Lambda to the existing import list from monai.transforms.utility.array, after Identity. Place class Lambdad after class ConcatItemsd and before the alias block.
- monai/transforms/utility/dictionary.py: append, as the last line of the file, one alias statement that binds the names LambdaD and LambdaDict to Lambdad, in the same format as the neighboring alias lines.
- monai/transforms/__init__.py: no edit. Its star imports export Lambda and Lambdad.
- docs/source/transforms.rst: see Documentation.

## Dependencies
- In dictionary.py, extend the existing typing import to also import Callable, keeping Optional.
- array.py already imports Callable; make no import change there.
- Add no third-party packages or requirement changes.

## Error handling
- Lambdad key validation (empty keys, unhashable keys) comes from the MapTransform base, which raises ValueError. Add no other checks.

## Workflows
- Lambdad construction runs key validation in the MapTransform base first; the callable assertion runs afterward, inside Lambda construction.

## Documentation
- Lambda class docstring: summary "Apply a user-defined lambda as a transform."; example on a numpy array of ones with shape (10, 2, 2), with a function that keeps the first four entries of the first axis, printed shape (4, 2, 2); Args entry "func: Lambda/function to be applied."
- Lambdad class docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; example with a dict holding keys image and label, Lambdad applied to label with the same slice, printed label shape (4, 2, 2); Args entries: keys, with the description "keys of the corresponding items to be transformed." followed by the line "See also: :py:class:`monai.transforms.compose.MapTransform`"; and func, "Lambda/function to be applied."
- docs/source/transforms.rst, section "Vanilla Transforms": add a `Lambda` entry after the SimulateDelay entry and before the SplitChannel entry. Format as its neighbors: backticked title, tilde underline of 8 characters, autoclass Lambda with :members: and :special-members: __call__.
- docs/source/transforms.rst, section "Dictionary-based Transforms": add a `Lambdad` entry after the ConcatItemsd entry and before the "Transform Adaptors" heading. Format as its neighbors: backticked title, tilde underline of 9 characters, autoclass Lambdad with :members: and :special-members: __call__.

## Behavioral acceptance criteria
- Lambda constructed with a callable returns that callable's result when applied to a numpy image.
- Lambdad with one callable applies it to every listed key and leaves other keys unchanged, on a copied dict; the input dict is unchanged.
- Lambdad accepts keys given as a dict keys view.
- A callable that is also iterable (such as nn.Sequential) is applied whole to each key, with no splitting and no key-count error.
- A non-callable func raises AssertionError at construction for both Lambda and Lambdad.

## Test requirements
- tests/test_lambda.py: class TestLambda subclassing NumpyImageTestCase2D from tests.utils, importing Lambda from monai.transforms.utility.array. Tests:
  - test_lambda_identity: define an identity function as a nested def statement inside the test method; compare its result on self.imt with Lambda's result using np.allclose.
  - test_lambda_slicing: define a nested def statement that returns self.imt sliced with all entries on axes 0 and 1, the first six entries on axis 2, and axis 3 taken in reverse with step 2; compare its result with Lambda's result using np.allclose.
- tests/test_lambdad.py: class TestLambdad subclassing NumpyImageTestCase2D, importing Lambdad from monai.transforms.utility.dictionary. Tests:
  - test_lambdad_identity: data is a dict with key "img" set to self.imt; keys is the dict's keys view; expected value is the identity function applied directly to self.imt, compared with the Lambdad output for "img" using np.allclose.
  - test_lambdad_slicing: same slicing function as test_lambda_slicing, keys as the dict's keys view, compared with np.allclose.
- Define every test function as a nested def statement; do not assign a lambda expression to a name (see the flake8 constraint in Implementation constraints).
- Use the 2020 MONAI Apache 2.0 license header and the unittest main guard, as in the existing tests.
- Test inputs are numpy images from self.imt only. Do not use Python lists as inputs, and do not add arithmetic such as adding a constant to an input.
- Do not edit or delete existing tests.

