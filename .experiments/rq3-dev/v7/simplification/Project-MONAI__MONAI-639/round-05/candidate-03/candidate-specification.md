## API contracts
- Lambda subclasses Transform. Required callable func, no default, is stored unchanged as attribute func. Non-callable func raises AssertionError "func must be callable". Calling returns func applied to img.
- Lambdad subclasses MapTransform with required keys (KeysCollection), then func (callable, no default). Keys go to MapTransform; attribute lambd is a Lambda of func.
- func applies to every key, never split; lists or tuples raise AssertionError.
- Calling Lambdad shallow-copies data, applies lambd to each value in key order, returns the copy. Missing keys raise KeyError; input stays unmodified.

## Implementation constraints
- dictionary.py imports Callable from typing and Lambda from monai.transforms.utility.array.
- Never call ensure_tuple_rep on func; add no keys validation beyond MapTransform's; line length 120.

## Module architecture
- array.py: Lambda after SimulateDelay.
- dictionary.py: Lambdad after ConcatItemsd.
- After ConcatItemsd's alias, add LambdaD = LambdaDict = Lambdad; no __all__ change.

## Documentation
- Lambda docstring: summary "Apply a user-defined lambda as a transform."; Args entry "func: Lambda/function to be applied."
- Lambda example: ones (10, 2, 2) array; func keeps first 4 along axis 0; prints (4, 2, 2).
- Lambdad docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; Args as neighbors.
- Lambdad example: image and label (10, 2, 2) arrays; key label; prints (4, 2, 2).
- transforms.rst: Lambda after SimulateDelay; Lambdad after ConcatItemsd.

## Test requirements
- tests/test_lambda.py and tests/test_lambdad.py: TestLambda and TestLambdad subclass NumpyImageTestCase2D; use self.imt; Lambdad data key img.
- test_lambda_identity and test_lambda_slicing (slice [:, :, :6, ::-2]) compare np.allclose to direct calls.
- test_lambdad_identity and test_lambdad_slicing mirror these, comparing img via data.keys().
- Mirror test_identity.py's license header and main guard; use numpy arrays only.
