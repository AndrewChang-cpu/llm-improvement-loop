Array and dictionary Lambda transforms

## Module architecture
- Add class Lambda to monai/transforms/utility/array.py at the end, after SimulateDelay.
- Add class Lambdad to monai/transforms/utility/dictionary.py after ConcatItemsd, before the alias block.
- In dictionary.py, import Lambda from monai.transforms.utility.array, after Identity. Add Callable to the typing import, after Optional.
- Append one chained alias line to the dictionary.py alias block binding LambdaD and LambdaDict to Lambdad.
- Utility modules define no __all__, so existing star imports export both classes.

## Implementation constraints
- Lambda subclasses Transform. Lambdad subclasses MapTransform and passes keys to the base constructor.
- Lambdad wraps func in one Lambda instance and applies that instance to each key.
- Pass func unchanged to Lambda. Do not inspect its type or iterability; a callable that is also iterable, such as torch Sequential, is applied whole.
- Do not use the per-key broadcast helper on func; Lambdad accepts exactly one callable.
- Lambdad's call writes transformed values into a copy of the input mapping, leaving the caller's mapping unmodified.
- Lambda's call applies func to the whole input and returns the result with no other processing.

## API contracts
- Lambda constructor: one parameter, func, annotated Callable, no default. If func is not callable, an assert statement with message exactly "func must be callable" raises AssertionError. Do not raise TypeError or ValueError.
- Lambda call: one argument, img; returns func(img).
- Lambdad constructor: parameters keys, then func, in that order. keys is annotated KeysCollection; func is annotated Callable. Accepts one callable only; no sequence form. A non-callable func fails through the Lambda constructor with the same AssertionError.
- Lambdad call: one argument, data; returns a new dict where each listed key holds the transformed value and other keys are unchanged.

## Documentation
- Lambda docstring: one-line summary "Apply a user-defined lambda as a transform." Args entry for func: "Lambda/function to be applied."
- Lambda example: a numpy array of shape 10 by 2 by 2, sliced to its first four rows, printing shape (4, 2, 2). Use numpy arrays only.
- Lambdad docstring: summary "Dictionary-based wrapper of" a reference to monai.transforms.Lambda. Args: keys with a see-also reference to MapTransform; func as in Lambda.
- Lambdad example: an image and a label array of shape 10 by 2 by 2; transform the label and print its shape (4, 2, 2).
- docs/source/transforms.rst: add a Lambda section in Vanilla Transforms directly before SplitChannel, and a Lambdad section in Dictionary-based Transforms after ConcatItemsd, before the Transform Adaptors heading.
- Each new section mirrors its neighbors: backticked class name heading, equal-length tilde underline, autoclass directive with members and __call__ special-member options.

## Test requirements
- tests/test_lambda.py: class TestLambda subclasses NumpyImageTestCase2D and uses self.imt as input. test_lambda_identity uses an identity function; test_lambda_slicing uses x[:, :, :6, ::-2]. Compare each with np.allclose against the function applied directly.
- tests/test_lambdad.py: class TestLambdad subclasses NumpyImageTestCase2D with a data dict holding self.imt under key "img". test_lambdad_identity and test_lambdad_slicing construct Lambdad with keys=data.keys() and compare the "img" output with the function applied directly.
- Use the Apache license header with "Copyright 2020 MONAI Consortium", as sibling test files do.
- Write no test that passes a list or sequence as func or as input data.
