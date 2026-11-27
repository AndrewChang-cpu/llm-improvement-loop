## API contracts
- Lambda subclasses Transform; required func is callable, no default.
- Lambda stores func unchanged as attribute func. Non-callable func raises AssertionError "func must be callable".
- Lambda call returns func applied to img, unprocessed.
- Lambdad subclasses MapTransform; required keys (KeysCollection), then func (callable, no default).
- Lambdad passes keys to MapTransform and stores a Lambda built from func as attribute lambd.
- func applies to every key, never split even if iterable (e.g. torch.nn.Sequential); lists or tuples of callables fail the AssertionError.
- Lambdad call shallow-copies data, applies lambd to each value in key order, returns the copy.
- A missing key raises KeyError; the input dict is not modified.

## Implementation constraints
- dictionary.py imports Callable from typing and Lambda from monai.transforms.utility.array.
- Never call ensure_tuple_rep on func. Add no key validation beyond MapTransform.
- Line length 120.

## Module architecture
- monai/transforms/utility/array.py: Lambda after SimulateDelay.
- monai/transforms/utility/dictionary.py: Lambdad after ConcatItemsd; add alias LambdaD = LambdaDict = Lambdad after the ConcatItemsd alias; no __all__ or exports.

## Documentation
- Lambda docstring: summary "Apply a user-defined lambda as a transform."; Args entry "func: Lambda/function to be applied."; example: ones (10, 2, 2) array, func keeping first 4 along axis 0, prints (4, 2, 2).
- Lambdad docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; Args as in neighbors; example: image and label arrays (10, 2, 2), key label, prints (4, 2, 2).
- transforms.rst: Lambda autoclass after SimulateDelay; Lambdad autoclass after ConcatItemsd.

## Test requirements
- tests/test_lambda.py: class TestLambda subclasses NumpyImageTestCase2D; use self.imt.
- test_lambda_identity and test_lambda_slicing (slice [:, :, :6, ::-2]) compare np.allclose to direct calls.
- tests/test_lambdad.py: class TestLambdad subclasses NumpyImageTestCase2D; data dict key img set to self.imt.
- test_lambdad_identity and test_lambdad_slicing mirror these using data.keys().
- Copy the license header and unittest.main() guard from tests/test_identity.py. Pass numpy arrays only.
