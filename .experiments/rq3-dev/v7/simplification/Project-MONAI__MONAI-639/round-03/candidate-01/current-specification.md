## API contracts
- Lambda: subclass of Transform with required parameter func (callable, no default).
- Lambda stores func unchanged as attribute func. A non-callable func raises AssertionError with message "func must be callable".
- Lambda call returns func applied to img, unprocessed.
- Lambdad: subclass of MapTransform; required parameters keys (KeysCollection), then func (callable, no default).
- Lambdad passes keys to MapTransform, then stores one Lambda built from func as attribute lambd.
- func is one callable applied to every key, never split, even if iterable (e.g. torch.nn.Sequential).
- Lists or tuples of callables are not accepted; the AssertionError from Lambda propagates.
- Lambdad call shallow-copies data, replaces each key's value with lambd applied to it in key order, and returns the copy.
- A missing key raises KeyError; the input dict is not modified.

## Implementation constraints
- Import Callable from typing and Lambda from monai.transforms.utility.array into dictionary.py.
- Do not call ensure_tuple_rep or check func's length; that would treat iterable callables as sequences.
- Use the inherited MapTransform keys handling; add no keys validation.
- Line length 120.

## Module architecture
- monai/transforms/utility/array.py: Lambda class appended after SimulateDelay.
- monai/transforms/utility/dictionary.py: Lambdad class after ConcatItemsd, before the alias block.
- Add alias LambdaD = LambdaDict = Lambdad after the ConcatItemsd alias. Add no __all__ or export lines.

## Documentation
- Lambda docstring: summary "Apply a user-defined lambda as a transform."; Args entry "func: Lambda/function to be applied."
- Lambda example: ones array of shape (10, 2, 2); func keeps the first 4 along axis 0; printed shape (4, 2, 2).
- Lambdad docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; keys Args as in neighbors; func as in Lambda.
- Lambdad example: image and label arrays of shape (10, 2, 2); key label; printed shape (4, 2, 2).
- transforms.rst: Lambda autoclass after SimulateDelay in Vanilla Transforms; Lambdad autoclass after ConcatItemsd in Dictionary-based Transforms.

## Test requirements
- tests/test_lambda.py: class TestLambda subclasses NumpyImageTestCase2D from tests.utils; use self.imt.
- test_lambda_identity (identity function) and test_lambda_slicing (slice [:, :, :6, ::-2]) compare np.allclose to direct calls.
- tests/test_lambdad.py: class TestLambdad subclasses NumpyImageTestCase2D; data dict with key img set to self.imt.
- test_lambdad_identity and test_lambdad_slicing use the same functions, take keys from data.keys(), and compare the img item.
- Use the license header and unittest.main() guard of tests/test_identity.py.
- Pass numpy arrays only.
