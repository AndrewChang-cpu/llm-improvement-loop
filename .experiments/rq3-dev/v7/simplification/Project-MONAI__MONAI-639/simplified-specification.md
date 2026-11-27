## API contracts
- Lambda subclasses Transform; required parameter func is callable, no default, stored unchanged as attribute func. A non-callable func raises AssertionError "func must be callable". Call returns func applied to img, unprocessed.
- Lambdad subclasses MapTransform; required parameters: keys (KeysCollection), then func (callable, no default).
- Lambdad passes keys to MapTransform; attribute lambd is a Lambda built from func.
- func is one callable applied to every key, never split even if iterable; lists or tuples raise AssertionError.
- Lambdad call shallow-copies data, applies lambd to each value in key order, returns the copy.
- A missing key raises KeyError; the input dict is unmodified.

## Implementation constraints
- dictionary.py imports Callable from typing and Lambda from monai.transforms.utility.array.
- Never call ensure_tuple_rep on func.
- Add no keys validation beyond MapTransform's.
- Line length 120.

## Module architecture
- monai/transforms/utility/array.py: Lambda class after SimulateDelay.
- monai/transforms/utility/dictionary.py: Lambdad class after ConcatItemsd.
- Add alias LambdaD = LambdaDict = Lambdad after ConcatItemsd's alias; no __all__ change.

## Documentation
- Lambda docstring: summary "Apply a user-defined lambda as a transform."; Args entry "func: Lambda/function to be applied."
- Lambda example: ones (10, 2, 2) array; func keeps first 4 along axis 0; prints (4, 2, 2).
- Lambdad docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; Args as neighbors and Lambda.
- Lambdad example: image and label arrays (10, 2, 2); key label; prints (4, 2, 2).
- transforms.rst: Lambda autoclass after SimulateDelay; Lambdad autoclass after ConcatItemsd.

## Test requirements
- tests/test_lambda.py: class TestLambda subclasses NumpyImageTestCase2D; use self.imt.
- test_lambda_identity and test_lambda_slicing (slice [:, :, :6, ::-2]) compare np.allclose to direct calls.
- tests/test_lambdad.py: class TestLambdad subclasses NumpyImageTestCase2D; data key img is self.imt.
- test_lambdad_identity and test_lambdad_slicing mirror these via data.keys(), comparing the img item.
- Mirror tests/test_identity.py's license header and unittest.main() guard.
- Pass numpy arrays only.
