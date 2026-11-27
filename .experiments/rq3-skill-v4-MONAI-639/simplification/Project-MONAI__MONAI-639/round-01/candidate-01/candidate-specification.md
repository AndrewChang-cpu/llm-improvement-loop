Array and dictionary Lambda transforms

## Module architecture
- Add class Lambda to monai/transforms/utility/array.py at the end of the file, after SimulateDelay.
- Add class Lambdad to monai/transforms/utility/dictionary.py after ConcatItemsd, before the alias block.
- In dictionary.py, add Lambda to the import from monai.transforms.utility.array, after Identity. Add Callable to the typing import, after Optional.
- Append one chained alias line binding LambdaD and LambdaDict to Lambdad, matching neighbors.
- No __all__ is defined, so star imports in monai/transforms/__init__.py export both classes.

## Implementation constraints
- Lambda subclasses Transform. Lambdad subclasses MapTransform and passes keys to the base constructor.
- Lambdad builds one Lambda from func and applies that instance to each key.
- Pass func unchanged to Lambda. Do not inspect its type or iterability; a callable that is also iterable, such as torch Sequential, is applied whole.
- Do not use the per-key broadcast helper on func. Lambdad accepts exactly one callable.
- Lambdad's call writes into a new dict copied from the input; the caller's mapping is unchanged.
- Lambda's call applies func to the whole input, with no other processing.

## API contracts
- Lambda constructor: one parameter named func, annotated Callable, no default. If func is not callable, assert with the exact message "func must be callable", raising AssertionError (not TypeError or ValueError).
- Lambda call: one argument named img; returns the result of calling func on img.
- Lambdad constructor: parameters keys, then func. keys is annotated KeysCollection; func is annotated Callable.
- Lambdad: func is one callable applied to every listed key; no sequence-of-callables form. A non-callable func fails through the Lambda constructor with the same AssertionError.
- Lambdad call: one argument named data; returns a new dict where each listed key holds the transformed value. Other keys are unchanged.

## Documentation
- Lambda docstring: one-line summary "Apply a user-defined lambda as a transform." Args entry for func: "Lambda/function to be applied."
- Lambda docstring example: a numpy array of shape 10 by 2 by 2, sliced to its first four rows, printing shape (4, 2, 2). Use numpy arrays only.
- Lambdad docstring: summary "Dictionary-based wrapper of" a reference to monai.transforms.Lambda. Args: keys with a see-also reference to MapTransform, and func as in Lambda.
- Lambdad docstring example: an image and a label array of shape 10 by 2 by 2; transform label, print its shape (4, 2, 2).
- docs/source/transforms.rst: add a Lambda section in Vanilla Transforms directly before SplitChannel; add a Lambdad section in Dictionary-based Transforms after ConcatItemsd and before Transform Adaptors.
- Each new section: backticked class name heading, tilde underline of equal length, autoclass directive, members and special-members __call__ options, as neighbors.

## Test requirements
- tests/test_lambda.py: class TestLambda subclasses NumpyImageTestCase2D and uses self.imt as input. test_lambda_identity uses an identity function; test_lambda_slicing uses x[:, :, :6, ::-2]. Compare each with np.allclose against the function applied directly.
- tests/test_lambdad.py: class TestLambdad subclasses NumpyImageTestCase2D; data dict has key "img" holding self.imt. Both test_lambdad_identity and test_lambdad_slicing construct Lambdad with keys=data.keys() and compare the "img" output with the direct function result.
- Use the Apache license header "Copyright 2020 MONAI Consortium", as sibling test files do.
- Write no test passing a list or sequence as func or input data.
