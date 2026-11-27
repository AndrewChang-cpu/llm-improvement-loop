feat(event_handler): add exception handling mechanism for AppSyncResolver

<!-- markdownlint-disable MD041 MD043 -->
**Issue number:** #2184

## Summary

### Changes

This PR introduces a new feature to handle exceptions in `AppSyncResolver` using a standard error handling mechanism, similar to the one used for HTTP Resolvers. Currently, there is no built-in support for exception handling in `AppSyncResolver`, and this PR aims to address that gap.

**Changes**

1. **Added exception catching function**: A new decorator `@app.exception_handler` has been implemented to catch and handle exceptions raised during the execution of AppSync resolvers. This decorator allows developers to define custom error handling logic based on the type of exception raised.

2. **Added tests**: Test cases have been added to ensure the proper functioning of the exception handling mechanism and to maintain code quality.

3. **Added documentation**: The usage and implementation details of the `@app.exception_handler` decorator have been documented to provide guidance for developers who wish to utilize this new feature.

**Note**

It's important to note that this exception handling mechanism is not supported when using single async resolvers.


### User experience

```python
from aws_lambda_powertools.event_handler import AppSyncResolver

app = AppSyncResolver()

@app.exception_handler(ValueError)
def handle_value_error(ex: ValueError):
    return {"message": "error"}

@app.resolver(field_name="createSomething")
def create_something(id: str):
    raise ValueError("Error")

def lambda_handler(event, context):
    return app.resolve(event, context)
```

## Checklist

If your change doesn't seem to apply, please leave them unchecked.

* [x] [Meet tenets criteria](https://docs.powertools.aws.dev/lambda/python/#tenets)
* [x] I have performed a self-review of this change
* [x] Changes have been tested
* [x] Changes are documented
* [x] PR title follows [conventional commit semantics](https://github.com/aws-powertools/powertools-lambda-python/blob/develop/.github/semantic.yml)

<details>
<summary>Is this a breaking change?</summary>

**RFC issue number**:

Checklist:

* [ ] Migration process documented
* [ ] Implement warnings (if it can live side by side)

</details>

## Acknowledgment

By submitting this pull request, I confirm that you can use, modify, copy, and redistribute this contribution, under the terms of your choice.

**Disclaimer**: We value your time and bandwidth. As such, any pull requests created on non-triaged issues might not be successful.

