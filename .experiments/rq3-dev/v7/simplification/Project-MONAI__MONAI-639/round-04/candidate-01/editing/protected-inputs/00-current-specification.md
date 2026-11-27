## API contracts
- Lambda subclasses Transform; required parameter func is callable with no default.
- Lambda stores func unchanged as attribute func; non-callable func raises AssertionError "func must be callable".
- Lambda call returns func applied to img, unprocessed.
- Lambdad subclasses MapTransform; required parameters are keys (KeysCollection), then func (callable, no default).
- Lambdad passes keys to MapTransform and stores a Lambda built from func as attribute lambd.
- func is one callable applied to every key, never split even if iterable (e.g. torch.nn.Sequential).
- Lists or tuples of callables are rejected by Lambda's AssertionError.
- Lambdad call shallow-copies data, applies lambd to each value in key order, and returns the copy.
- A missing key raises KeyError; input dict is not modified.

## Implementation constraints
- Import Callable from typing and Lambda from monai.transforms.utility.array into dictionary.py.
- Never call ensure_tuple_rep on func, so iterable callables stay unsplit.
- Add no keys validation beyond inherited MapTransform handling.
- Line length 120.

## Module architecture
- monai/transforms/utility/array.py: Lambda class after SimulateDelay.
- monai/transforms/utility/dictionary.py: Lambdad class after ConcatItemsd.
- Add alias LambdaD = LambdaDict = Lambdad after ConcatItemsd's alias; add no __all__ or exports.

## Documentation
- Lambda docstring: summary "Apply a user-defined lambda as a transform."; Args entry "func: Lambda/function to be applied."
- Lambda example: ones (10, 2, 2) array; func keeps first 4 along axis 0; prints (4, 2, 2).
- Lambdad docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; Args as in neighbors and Lambda.
- Lambdad example: image and label arrays shaped (10, 2, 2); key label; prints (4, 2, 2).
- transforms.rst: Lambda autoclass after SimulateDelay; Lambdad autoclass after ConcatItemsd.

## Test requirements
- tests/test_lambda.py: class TestLambda subclasses NumpyImageTestCase2D; use self.imt.
- test_lambda_identity (identity function) and test_lambda_slicing (slice [:, :, :6, ::-2]) compare np.allclose to direct calls.
- tests/test_lambdad.py: class TestLambdad subclasses NumpyImageTestCase2D; data dict with key img set to self.imt.
- test_lambdad_identity and test_lambdad_slicing mirror these, using keys from data.keys() and comparing the img item.
- Use the license header and unittest.main() guard of tests/test_identity.py.
- Pass numpy arrays only.
