## API contracts
- Lambda: Transform subclass with required parameter func (callable, no default).
- Lambda stores func unchanged as attribute func; a non-callable raises AssertionError "func must be callable". Calling Lambda returns func applied to img, unprocessed.
- Lambdad: MapTransform subclass; required parameters keys (KeysCollection), then func (callable, no default).
- Lambdad passes keys to MapTransform and stores a Lambda built from func as lambd.
- func is one callable applied to every key, never split, even if iterable (torch.nn.Sequential).
- Lists or tuples of callables are rejected by the propagated Lambda AssertionError.
- Lambdad call shallow-copies data, applies lambd to each key's value, and returns the copy.
- A missing key raises KeyError without modifying the input dict.

## Implementation constraints
- Import Callable (typing) and Lambda (monai.transforms.utility.array) into dictionary.py.
- Do not call ensure_tuple_rep or check func's length, which would treat iterables as sequences.
- Use inherited MapTransform keys handling; add no keys validation.
- Line length 120.

## Module architecture
- monai/transforms/utility/array.py: Lambda class appended after SimulateDelay.
- monai/transforms/utility/dictionary.py: Lambdad class after ConcatItemsd, before aliases.
- Add alias LambdaD = LambdaDict = Lambdad after ConcatItemsd's alias; add no __all__ or export lines.

## Documentation
- Lambda docstring: summary "Apply a user-defined lambda as a transform."; Args entry "func: Lambda/function to be applied."
- Lambda example: ones array (10, 2, 2); func keeps first 4 along axis 0; printed shape (4, 2, 2).
- Lambdad docstring: summary "Dictionary-based wrapper of :py:class:`monai.transforms.Lambda`."; keys and func Args as in neighbors.
- Lambdad example: image and label arrays (10, 2, 2); key label; printed shape (4, 2, 2).
- transforms.rst: Lambda autoclass after SimulateDelay (Vanilla Transforms); Lambdad after ConcatItemsd (Dictionary-based Transforms).

## Test requirements
- tests/test_lambda.py: TestLambda subclasses NumpyImageTestCase2D (tests.utils) using self.imt.
- test_lambda_identity (identity) and test_lambda_slicing (slice [:, :, :6, ::-2]) compare np.allclose to direct calls.
- tests/test_lambdad.py: TestLambdad subclasses NumpyImageTestCase2D; data dict key img maps to self.imt.
- test_lambdad_identity and test_lambdad_slicing reuse those functions over data.keys() and compare the img item.
- Use the license header and unittest.main() guard of tests/test_identity.py. Pass numpy arrays only.
