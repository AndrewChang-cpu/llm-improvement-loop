ENH: GLM models now save the names of input Pandas Series

Offset, exposure, freq_weights and var_weights have the name of the series saved on the model object. They can be accessed via the class properties.

Closes #9100

- [x] closes #9100
- [x] tests added / passed. 
- [x] code/documentation is well formatted.  
- [x] properly formatted commit message. See 
      [NumPy's guide](https://docs.scipy.org/doc/numpy-1.15.1/dev/gitwash/development_workflow.html#writing-the-commit-message). 

Getting this as a starting point.  This enables the feature for GLM's. Happy to make any recommended changes.

I didn't edit the release notes, wasn't sure if this would be worth mentioning. Kept the smaller notes in the commit message for now.

I opted for only doing one dimensional arrays in the helper because the caller would need to check the shape if it returned more than one name. Seems like a separate helper for multi dimensional might be needed unless there's a different way we were expecting to use it.

