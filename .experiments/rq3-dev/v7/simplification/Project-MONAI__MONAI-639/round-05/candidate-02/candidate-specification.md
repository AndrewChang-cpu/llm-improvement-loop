## API contracts
- Lambda subclasses Transform. Required parameter func (callable, no default) is stored unchanged as attribute func; a non-callable raises AssertionError "func must be callable". Calling returns func applied to img, unprocessed.
- Lambdad subclasses MapTransform; required parameters keys (KeysCollection) then func (callable, no default). Attribute lambd: a Lambda wrapping func.
- func is one callable for all keys, never split even if iterable; lists or tuples raise AssertionError.
- Calling Lambdad shallow-copies data, applies lambd to each value in key order, and returns it. A missing key raises KeyError; input stays unmodified.

## Implementation constraints
- dictionary.py imports Callable (typing) and Lambda (monai.transforms.utility.array).
- Never call ensure_tuple_rep on func; add no keys validation beyond MapTransform's; line length 120.

## Module architecture
- monai/transforms/utility/array.py: Lambda class after SimulateDelay.
- monai/transforms/utility/dictionary.py: Lambdad class after ConcatItemsd.
- After ConcatItemsd's alias, add LambdaD = LambdaDict = Lambdad; leave __all__ unchanged.

## Documentation
- Lambda docstring: summary "Apply a user-defined lambda as a transform."; Args entry "func: Lambda/function to be applied."
- Examples: Lambda uses ones (10, 2, 2) and func keeps first 4 along axis 0; Lambdad uses image and label (10, 2, 2) with key label; both print (4, 2, 2).
- Lambdad docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; Args as Lambda's.
- transforms.rst: Lambda autoclass after SimulateDelay; Lambdad autoclass after ConcatItemsd.

## Test requirements
- tests/test_lambda.py: TestLambda subclasses NumpyImageTestCase2D; use self.imt. test_lambda_identity and test_lambda_slicing (slice [:, :, :6, ::-2]) compare np.allclose to direct calls.
- tests/test_lambdad.py: TestLambdad subclasses NumpyImageTestCase2D; data key img is self.imt. test_lambdad_identity and test_lambdad_slicing mirror these via data.keys().
- Mirror tests/test_identity.py's license header and main guard. Pass numpy arrays only.
