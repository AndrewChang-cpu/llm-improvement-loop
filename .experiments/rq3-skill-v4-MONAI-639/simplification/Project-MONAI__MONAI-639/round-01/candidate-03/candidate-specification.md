Array and dictionary Lambda transforms

## Module architecture
- Add class Lambda to monai/transforms/utility/array.py after SimulateDelay.
- Add class Lambdad to monai/transforms/utility/dictionary.py after ConcatItemsd, before the alias block.
- In dictionary.py, import Lambda from monai.transforms.utility.array, after Identity.
- Add one chained alias line at the end of the alias block, binding LambdaD and LambdaDict to Lambdad.
- Utility modules define no __all__, so existing star imports export both classes.

## Implementation constraints
- Lambda subclasses Transform. Lambdad subclasses MapTransform and passes keys to the base constructor.
- Lambdad builds one Lambda from func and applies that instance to each key.
- Pass func unchanged to Lambda without inspecting its type or iterability; iterable callables such as torch Sequential are applied whole.
- Do not apply the per-key broadcast helper to func; Lambdad accepts exactly one callable.
- Lambdad copies the input mapping into a new dict and writes transformed values there; the caller's mapping is not modified.
- Lambda returns func applied to the whole input, with no other processing.
- In dictionary.py, add Callable to the existing typing import, after Optional.

## API contracts
- Lambda constructor: one parameter, func, annotated Callable, no default. If func is not callable, an assert with the exact message "func must be callable" raises AssertionError, not TypeError or ValueError.
- Lambda call: one argument, img; returns func applied to img.
- Lambdad constructor: parameters keys, then func, in that order. keys is annotated KeysCollection; func is annotated Callable.
- Lambdad: one callable applied to every listed key. Do not add a sequence-of-callables form.
- Lambdad with non-callable func raises the same AssertionError via Lambda.
- Lambdad call: one argument, data; returns a new dict with each listed key transformed and other keys unchanged.

## Documentation
- Lambda docstring: summary "Apply a user-defined lambda as a transform." Args entry for func: "Lambda/function to be applied."
- Lambda docstring example: a numpy array of shape 10 by 2 by 2, sliced to its first four rows, printing shape (4, 2, 2).
- Lambdad docstring: summary "Dictionary-based wrapper of" a reference to monai.transforms.Lambda. Args: keys with a see-also reference to MapTransform, and func as in Lambda.
- Lambdad docstring example: image and label arrays of shape 10 by 2 by 2; transform the label, print its shape (4, 2, 2).
- docs/source/transforms.rst: add a Lambda section in Vanilla Transforms directly before the SplitChannel section.
- docs/source/transforms.rst: add a Lambdad section in Dictionary-based Transforms after ConcatItemsd, before the Transform Adaptors heading.
- Each new section mirrors its neighbors: backticked class name heading, equal-length tilde underline, autoclass directive with members and special-members __call__.

## Test requirements
- tests/test_lambda.py: class TestLambda subclasses NumpyImageTestCase2D; use self.imt as input.
- tests/test_lambda.py: test_lambda_identity uses an identity function; test_lambda_slicing uses the function x[:, :, :6, ::-2]. Compare with np.allclose to the directly applied function.
- tests/test_lambdad.py: class TestLambdad subclasses NumpyImageTestCase2D; data dict has key "img" holding self.imt.
- tests/test_lambdad.py: test_lambdad_identity and test_lambdad_slicing construct Lambdad with keys=data.keys() and compare the "img" output with the directly applied function.
- Use the Apache header, "Copyright 2020 MONAI Consortium", as sibling tests do.
- Write no test that passes a list or sequence as func or as input data.
