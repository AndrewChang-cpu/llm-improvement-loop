# Lambda and Lambdad transforms

## API contracts
- Lambda is a class in monai/transforms/utility/array.py, subclassing Transform. Its constructor takes one parameter named func, annotated Callable, with no default. It stores func as attribute func and does not call a parent constructor.
- Lambda.__call__ takes one parameter named img and returns the result of calling func on img, unchanged. It performs no copy, type check, or shape check.
- Lambdad is a class in monai/transforms/utility/dictionary.py, subclassing MapTransform. Its constructor takes two parameters in this order: keys, annotated KeysCollection, with no default; func, annotated Callable, with no default.
- func is exactly one callable. Do not accept lists or sequences of callables. Do not split a callable by iterability: a callable that is also iterable (for example a torch nn.Sequential) is applied whole.
- Lambdad constructor: passes keys to the MapTransform base constructor, then creates a Lambda from func and stores it as attribute lambd.
- Lambdad.__call__ takes one parameter named data and returns a new dict. It creates a shallow copy of data, then for each key in self.keys replaces the copied value with lambd applied to that value. Keys not listed are unchanged. The input dict is not mutated.
- Invalid func: when func is not callable, both Lambda and Lambdad raise AssertionError, raised by an assert statement whose condition is the built-in callable check on func, with message text `func must be callable`. Do not raise TypeError or ValueError.

## Implementation constraints
- Key normalization and key validation come from the existing MapTransform base. Do not add per-key broadcasting of func, and do not call the ensure_tuple_rep helper for func.
- Lambdad delegates the per-key call to Lambda. Do not duplicate callable logic in Lambdad.
- Do not change existing classes, existing alias lines, or existing docstrings except as listed below.

## Module architecture
- monai/transforms/utility/array.py: append class Lambda at the end of the file, after SimulateDelay.
- monai/transforms/utility/dictionary.py: add Lambda to the existing `from monai.transforms.utility.array import (...)` list, after Identity. Place class Lambdad after class ConcatItemsd and before the alias block.
- Append the alias line `LambdaD = LambdaDict = Lambdad` as the last line of dictionary.py, after the ConcatItemsD alias line, in the same format as its neighbors.
- monai/transforms/__init__.py: no edit. Its star imports export Lambda and Lambdad.
- docs/source/transforms.rst: see Documentation.

## Dependencies
- In dictionary.py, extend the existing typing import to also import Callable, keeping Optional.
- array.py already imports Callable; make no import change there.
- Add no third-party packages or requirement changes.

## Error handling
- Lambdad key validation (empty keys, unhashable keys) comes from the MapTransform base. Add no other checks.

## Workflows
- Lambdad construction runs key validation in the MapTransform base first; the callable assertion runs afterward, inside Lambda construction.

## Documentation
- Lambda class docstring: summary "Apply a user-defined lambda as a transform."; example with a numpy array of ones shape (10, 2, 2), func slicing the first axis to the first four entries, printed shape (4, 2, 2); Args entry "func: Lambda/function to be applied."
- Lambdad class docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; example with keys image and label, Lambdad applied to label with the same slice, printed label shape (4, 2, 2); Args entries for keys ("See also: :py:class:`monai.transforms.compose.MapTransform`") and func ("Lambda/function to be applied.").
- docs/source/transforms.rst, section "Vanilla Transforms": add a `Lambda` entry after the SimulateDelay entry and before the SplitChannel entry. Format as its neighbors: backticked title, tilde underline of 8 characters, autoclass Lambda with :members: and :special-members: __call__.
- docs/source/transforms.rst, section "Dictionary-based Transforms": add a `Lambdad` entry after the ConcatItemsd entry and before the "Transform Adaptors" heading. Format as its neighbors: backticked title, tilde underline of 9 characters, autoclass Lambdad with :members: and :special-members: __call__.

## Behavioral acceptance criteria
- Lambda(func) applied to a numpy image returns func(img).
- Lambdad with one callable applies it to every listed key and leaves other keys unchanged, on a copied dict; the input dict is unchanged.
- Lambdad accepts keys given as a dict_keys view (for example data.keys()).
- A callable that is also iterable (such as nn.Sequential) is applied whole to each key, with no splitting and no ValueError from key count.
- A non-callable func raises AssertionError at construction for both Lambda and Lambdad.

## Test requirements
- tests/test_lambda.py: class TestLambda subclassing NumpyImageTestCase2D from tests.utils, importing Lambda from monai.transforms.utility.array. Tests: test_lambda_identity (identity function on self.imt, compared with np.allclose) and test_lambda_slicing (function returning x[:, :, :6, ::-2] on self.imt, compared with np.allclose).
- tests/test_lambdad.py: class TestLambdad subclassing NumpyImageTestCase2D, importing Lambdad from monai.transforms.utility.dictionary. Tests: test_lambdad_identity (data dict with key "img" set to self.imt, keys=data.keys(), expected value from applying the identity function directly) and test_lambdad_slicing (same slice as above, compared with np.allclose).
- Use the 2020 MONAI Apache 2.0 license header and the unittest main guard, as in the existing tests.
- Test inputs are numpy images from self.imt only. Do not use Python lists as inputs, and do not add arithmetic such as adding a constant to an input.
- Do not edit or delete existing tests.

