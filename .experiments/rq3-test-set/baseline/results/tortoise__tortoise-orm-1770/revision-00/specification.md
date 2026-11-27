Add `table_name_generator` attribute to Meta for dynamic table name generation

<!--- Provide a general summary of your changes in the Title above -->
Add Table Name Generator Feature

## Description
<!--- Describe your changes in detail -->
This PR adds a new `table_name_generator` attribute to the Model Meta class. This allows users to dynamically generate table names using a custom function instead of explicitly setting the table name or relying on defaults.

The feature includes:
- New `table_name_generator` Meta attribute that accepts a callable
- Generator function receives the model class as an argument and returns the table name
- Maintains precedence where explicit `table` name overrides generated names
- Comprehensive test suite and documentation

## Motivation and Context
<!--- Why is this change required? What problem does it solve? -->
<!--- If it fixes an open issue, please link to the issue here. -->
This change provides users with more flexibility in how table names are generated. This should solve #1026 #1181

The feature promotes cleaner code by centralizing table naming logic and reducing repetition across models.

## How Has This Been Tested?
<!--- Please describe in detail how you tested your changes. -->
<!--- Include details of your testing environment, and the tests you ran to -->
<!--- see how your change affects other areas of the code, etc. -->
The implementation includes a comprehensive test suite that verifies:
1. Basic table name generation functionality
2. Precedence of explicit table names over generated names
3. Default behavior when no generator is provided

Tests are implemented using the existing tortoise.contrib.test.TestCase class and follow the project's testing patterns. All tests pass in the current test environment.

Test scenarios cover:
- Models with table name generator
- Models with both explicit table name and generator
- Models without any table name configuration

## Checklist:
<!--- Go over all the following points, and put an `x` in all the boxes that apply. -->
<!--- If you're unsure about any of these, don't hesitate to ask. We're here to help! -->
- [x] My code follows the code style of this project.
- [x] My change requires a change to the documentation.
- [x] I have updated the documentation accordingly.
- [x] I have added the changelog accordingly.
- [x] I have read the **CONTRIBUTING** document.
- [x] I have added tests to cover my changes.
- [x] All new and existing tests passed.


