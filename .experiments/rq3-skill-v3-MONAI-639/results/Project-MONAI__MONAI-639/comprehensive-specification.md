Lambda and Lambdad transforms

## Goals
Add a Lambda array transform that applies one user callable to its input, and a Lambdad dictionary transform that applies that callable to selected keys.

## API contracts
- Lambda constructor: one required parameter named func, annotated Callable, with no default. It stores the callable as instance attribute func. If func is not callable, it raises AssertionError from an assert statement whose message is exactly "func must be callable". No other exception class is used.
- Lambda is a subclass of Transform. Its call takes one positional parameter named img and returns the result of func applied to img. It takes no other parameters.
- Lambdad constructor: two parameters in this order: keys (KeysCollection), then func, annotated Callable, with no default. func is one callable applied to every listed key. Sequences of callables are not accepted, and func is never split per key, even when the callable is also iterable (for example a torch nn.Sequential module).
- Lambdad is a subclass of MapTransform. Its constructor first initializes the MapTransform base with keys, then creates exactly one Lambda from func and stores it as instance attribute lambd. For a non-callable func, the AssertionError therefore comes from Lambda, after key validation.
- Keys validation is inherited from MapTransform. A single hashable key, a sequence of hashable keys, or any non-string iterable such as a dict keys view is accepted. Empty keys raise ValueError with the message "keys unspecified". Non-hashable keys raise ValueError. Do not reimplement these checks.
- Lambdad's call takes one parameter named data and returns a new dict.

## Workflows
1. Lambda's call applies func to img and returns that result directly, without copying img.
2. Lambdad's call makes a shallow copy of the input mapping, replaces the value at each listed key with the result of lambd applied to that value, leaves unlisted keys unchanged, and returns the copy. The input mapping is never mutated.

## Module architecture
- monai/transforms/utility/array.py: add Lambda at the end of the file, after SimulateDelay.
- monai/transforms/utility/dictionary.py: add Lambdad after the ConcatItemsd class and before the alias block.
- monai/transforms/utility/dictionary.py: add Lambda to the existing import list from monai.transforms.utility.array, after Identity.
- monai/transforms/utility/dictionary.py: append the alias line "LambdaD = LambdaDict = Lambdad" as the last line of the alias block, after the ConcatItemsD line.
- Do not edit monai/transforms/__init__.py. The utility modules define no __all__, so their star imports already export Lambda, Lambdad, and the aliases.

## Implementation constraints
- Lambdad delegates the call to its lambd instance and duplicates no calling logic.
- Do not use the ensure_tuple_rep helper or any sequence detection on func, and do not add per-key function lists.
- Add no validation for func beyond the assert described in API contracts, and no new exception class.

## Dependencies
- dictionary.py: extend the existing typing import to "from typing import Optional, Callable", with Callable appended after Optional.
- Add no third-party imports and no module imports other than Lambda.

## Documentation
- Lambda docstring: summary "Apply a user-defined lambda as a transform." Example: a numpy array of ones with shape 10 by 2 by 2, transformed by a Lambda whose function returns the first four entries along the first axis, with the printed output shape (4, 2, 2). Use a numpy array in the example, not a list. Args entry: func, "Lambda/function to be applied."
- Lambdad docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`." Example: an input dict with keys 'image' and 'label', each a numpy array of shape 10 by 2 by 2, transformed by Lambdad with keys 'label' and the same first-four-entries function, with the printed 'label' shape (4, 2, 2). Args entries: keys, "keys of the corresponding items to be transformed." followed by "See also: :py:class:`monai.transforms.compose.MapTransform`"; and func, "Lambda/function to be applied."
- docs/source/transforms.rst: add a Lambda entry in the Vanilla Transforms section after the SimulateDelay entry, and a Lambdad entry in the Dictionary-based Transforms section after the ConcatItemsd entry. Each entry is a heading with the name in single backticks, an underline of tildes the same length as the heading, then an autoclass directive for the name with the members and special-members __call__ options, indented four spaces.

## Test requirements
- tests/test_lambda.py (new file): class TestLambda subclasses NumpyImageTestCase2D from tests/utils.py and uses self.imt as the image.
  - test_lambda_identity: an identity function passed as func by keyword; the Lambda output is allclose to the function applied to img.
  - test_lambda_slicing: a function returning img indexed as [:, :, :6, ::-2]; the Lambda output is allclose to the function applied to img.
- tests/test_lambdad.py (new file): class TestLambdad subclasses NumpyImageTestCase2D. Each test builds a dict with the single key "img" holding self.imt, and passes keys=data.keys().
  - test_lambdad_identity: output["img"] is allclose to the identity function applied to data["img"].
  - test_lambdad_slicing: output["img"] is allclose to the slicing function applied to data["img"].
- Pass only single callables in tests. Do not use plain lists as image data, and do not test lists of callables.
