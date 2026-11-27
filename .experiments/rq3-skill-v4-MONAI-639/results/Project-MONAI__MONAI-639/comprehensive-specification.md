Array and dictionary Lambda transforms

## Module architecture
- Add class Lambda to monai/transforms/utility/array.py at the end of the file, after SimulateDelay.
- Add class Lambdad to monai/transforms/utility/dictionary.py after ConcatItemsd and before the alias block.
- In dictionary.py, add Lambda to the existing import list from monai.transforms.utility.array, after Identity.
- Append one alias line at the end of the dictionary.py alias block, binding LambdaD and LambdaDict to Lambdad, in the chained form used by the neighbors.
- Utility modules define no __all__, so the existing star imports in monai/transforms/__init__.py export both classes.

## Implementation constraints
- Lambda subclasses Transform. Lambdad subclasses MapTransform and passes keys to the base constructor.
- Lambdad builds one Lambda from func and applies that instance to each key.
- Pass func unchanged to Lambda. Do not inspect func's type or iterability; a callable that is also iterable, such as torch Sequential, is applied whole.
- Do not use the per-key broadcast helper on func. Lambdad accepts exactly one callable.
- Lambdad's call copies the input mapping into a new dict and writes transformed values there. The caller's mapping is not modified.
- Lambda's call applies func to the whole input and returns the result with no other processing.
- In dictionary.py, add Callable to the existing typing import, after Optional.

## API contracts
- Lambda constructor: one parameter named func, annotated Callable, no default.
- Lambda constructor: if func is not callable, check with an assert statement whose message is exactly: func must be callable. Raises AssertionError. Do not raise TypeError or ValueError.
- Lambda call: one argument named img; returns the result of calling func on img.
- Lambdad constructor: parameters keys then func, in that order. keys is annotated KeysCollection; func is annotated Callable.
- Lambdad: func is one callable applied to every listed key. Do not add a sequence-of-callables form.
- Lambdad with non-callable func fails through the Lambda constructor with the same AssertionError.
- Lambdad call: one argument named data; returns a new dict in which each listed key holds the transformed value. Other keys are unchanged.

## Documentation
- Lambda docstring: one-line summary "Apply a user-defined lambda as a transform." Args entry for func: "Lambda/function to be applied."
- Lambda docstring example: a numpy array of shape 10 by 2 by 2, sliced to its first four rows, with printed shape (4, 2, 2). Use numpy arrays only.
- Lambdad docstring: summary "Dictionary-based wrapper of" a reference to monai.transforms.Lambda. Args: keys with a see-also reference to MapTransform, and func as in Lambda.
- Lambdad docstring example: an image and a label array of shape 10 by 2 by 2; transform label, print its shape (4, 2, 2).
- docs/source/transforms.rst: add a Lambda section in Vanilla Transforms directly before the SplitChannel section.
- docs/source/transforms.rst: add a Lambdad section in Dictionary-based Transforms after the ConcatItemsd section, before the Transform Adaptors heading.
- Each new section: backticked class name heading, tilde underline of the same length, autoclass directive, members and special-members __call__ options, as the neighbors.

## Test requirements
- tests/test_lambda.py: class TestLambda subclassing NumpyImageTestCase2D; use self.imt as input.
- tests/test_lambda.py: test_lambda_identity uses an identity function; test_lambda_slicing uses the function x[:, :, :6, ::-2]. Compare with np.allclose against the function applied directly.
- tests/test_lambdad.py: class TestLambdad subclassing NumpyImageTestCase2D; data dict with key "img" holding self.imt.
- tests/test_lambdad.py: test_lambdad_identity and test_lambdad_slicing construct Lambdad with keys=data.keys() and compare the "img" output with the function applied directly.
- Use the Apache license header with "Copyright 2020 MONAI Consortium", as the sibling test files do.
- Write no test that passes a list or sequence as func or as input data.
