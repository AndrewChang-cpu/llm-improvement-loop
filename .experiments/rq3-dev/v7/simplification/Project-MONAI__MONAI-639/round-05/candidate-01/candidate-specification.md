## API contracts
- Lambda subclasses Transform; required func (callable, no default) is stored unchanged as attribute func. A non-callable func raises AssertionError "func must be callable". Calling returns func applied to img, unprocessed.
- Lambdad subclasses MapTransform. Required parameters: keys (KeysCollection), then func (callable, no default). It passes keys to MapTransform; attribute lambd wraps func in a Lambda.
- One callable is applied to every key, never split; lists or tuples raise AssertionError.
- Lambdad call shallow-copies data, applies lambd to each value in key order, returns the copy. A missing key raises KeyError; input is unmodified.

## Implementation constraints
- dictionary.py imports Callable (typing) and Lambda (monai.transforms.utility.array).
- Never call ensure_tuple_rep on func. No keys validation beyond MapTransform's. Line length 120.

## Module architecture
- monai/transforms/utility/array.py: Lambda class after SimulateDelay.
- monai/transforms/utility/dictionary.py: Lambdad class after ConcatItemsd.
- Alias LambdaD = LambdaDict = Lambdad after ConcatItemsd's alias; no __all__ change.

## Documentation
- Lambda docstring: summary "Apply a user-defined lambda as a transform."; Args entry "func: Lambda/function to be applied."
- Lambda example: ones (10, 2, 2) array; func keeps first 4 along axis 0; prints (4, 2, 2).
- Lambdad docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; Args match neighbors.
- Lambdad example: image and label arrays (10, 2, 2); key label; prints (4, 2, 2).
- transforms.rst: Lambda autoclass after SimulateDelay; Lambdad autoclass after ConcatItemsd.

## Test requirements
- tests/test_lambda.py: class TestLambda subclasses NumpyImageTestCase2D; use self.imt. test_lambda_identity and test_lambda_slicing (slice [:, :, :6, ::-2]) compare np.allclose to direct calls.
- tests/test_lambdad.py: class TestLambdad subclasses NumpyImageTestCase2D; data key img is self.imt. test_lambdad_identity and test_lambdad_slicing mirror these.
- Mirror tests/test_identity.py's header and main guard.
