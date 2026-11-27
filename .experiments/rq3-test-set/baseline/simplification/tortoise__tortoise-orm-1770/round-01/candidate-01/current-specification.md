## Goals
- Let an application pass one optional callable to `Tortoise.init` that computes the database table name for every registered model that does not declare an explicit table name.
- Keep the existing default (the lowercased model class name) unchanged when no callable is supplied.

## Scope
- In scope: the `Tortoise.init` option, the class-level stored value on `Tortoise`, the resolution of default table names during Tortoise initialization, documentation, changelog entry, an example, and tests.
- Out of scope: any per-model `Meta` option or other per-model configuration for table naming; any naming logic at model class creation time; schema-generation, query, or backend changes; changes to how an explicit `table` in `Meta` is handled.
- The pull request text that describes a `Meta` attribute is superseded by the reference behavior and must not be implemented.

## Terminology
- Table name generator: an optional application-supplied callable that receives a model class and returns the table name as a string.
- Explicit table name: a non-empty table value declared in the model's own `Meta`. It always takes precedence.
- Default table name: the lowercased model class name, used when no explicit table name is declared and no generator is in effect.
- Initialized model: a model class whose table name has already been resolved by an earlier relation-initialization pass in the same process.

## Workflows
1. `Tortoise.init` accepts the generator (or none) as an option. After the configuration is parsed (from config, config file, or db_url) and before the apps are registered and their relations are initialized, it stores the value on the `Tortoise` class. This assignment happens on every call, so an init call without a generator stores none and replaces any earlier value.
2. During the existing relation-initialization pass, for each registered model in each app that is not yet marked as initialized:
   - Mark the model as initialized.
   - If the model already has an explicit table name, keep it.
   - Otherwise, if a generator is stored, call it with the model class and assign its returned string as the model's table name.
   - Otherwise, assign the lowercased class name, as today.
3. Table name resolution is one-time per model class per process. The initialized marker on a model's metadata is cleared only when the model class is created; a later `Tortoise.init`, and the app-registry reset performed by the test base class, do not clear it. A model that was initialized by an earlier init keeps the table name it received then, whatever generator a later init passes, and the generator is not re-invoked for it.
4. The same pass continues with foreign-key, one-to-one, and many-to-many processing unchanged. Models already marked as initialized are skipped by the existing guard.

## Data model
- The `Tortoise` class holds one optional callable at class level, defaulting to none.
- No new per-model metadata field is added. The result is stored in the model's existing table name field.

## API contracts
- `Tortoise.init` accepts an optional keyword parameter named `table_name_generator`, placed after the `routers` parameter, defaulting to none. Its type is an optional callable that takes a model class and returns a string.
- `Tortoise` exposes a class attribute with the same name, holding the stored callable or none.
- The generator is invoked with exactly one argument: the model class.
- The `Meta` option set for models is not changed.

## Module architecture
- Configuration and storage live in the `Tortoise` class in the package's initialization module, as a class-level attribute alongside the existing class-level attributes `apps` and `_inited`. The value is assigned in `Tortoise.init` after the config has been parsed.
- Resolution happens inside the existing per-model loop in relation initialization, in the same branch that already assigns the lowercased default. That branch is the single decision point for default naming.
- Model classes and the model metaclass are not involved in naming.

## Implementation constraints
- Do not add a per-model `Meta` option, a metaclass naming path, or any table name computation at class creation.
- Do not keep a second, independent default-name assignment. Extend the existing branch so the explicit-name check, the generator call, and the lowercased fallback form one decision.
- Reset the stored generator on every init call, including to none when omitted.
- Do not reset the initialized markers of models, and do not re-derive table names for models that are already initialized, in order to make a later init apply a different generator.
- Do not validate the generator or its return value, and do not wrap its exceptions. Exceptions raised by the generator propagate out of `Tortoise.init`.
- Type annotations in every new or changed Python file, including the example and the test module, use the standard `typing` module's generic forms (for example the `Type` and `Callable` names from `typing`). Do not use the builtin lowercase subscripted generic forms, because the project supports Python 3.8 and those forms fail at import time there.
- Typing imports are limited to the standard typing module. No new packages, lockfile, or project metadata changes.

## Validation
- Every new or changed Python file (the initialization module change, the example, and the test module) must pass the repository's ruff lint using the configuration in the project's pyproject file, which applies the default rule set with the E501 line-length rule ignored. In particular, remove any import the file does not use (unused imports fail lint).
- The example must run without error when executed directly as a script, as its docstring documents.

## Naming
- The keyword parameter and the class attribute must both be named exactly `table_name_generator`.

## Documentation
- Add a parameter entry for `table_name_generator` to the `Tortoise.init` docstring. It must state the argument passed (the model class), that the default is the lowercased model name when no generator is given, and give one short example of a prefix-style generator. Do not document a per-model `Meta` option.
- Add one changelog bullet to the existing "Added" list under the current unreleased version (0.21.7), citing PR 1770 in the same "(#1770)" form as the surrounding entries. Do not add a new heading.
- Provide a new runnable example file under the examples directory. It must:
  - set one generator through `Tortoise.init`;
  - define one model with no explicit table and one model with an explicit `table` in its `Meta`. Do not set an app value in the `Meta` of either example model;
  - register the models defined in the example file using the `__main__` module path, the same registration the other examples in the repository use. Do not register them by the example file's own module name or by a package path such as `examples.<name>`, because those fail or register no models when the file is run as a script;
  - print the resulting table name of each model and close connections.

## Behavioral acceptance criteria
- After `Tortoise.init` with a generator, a registered model with no explicit table that has not been initialized earlier in the same process has its table name equal to the generator's return value for that model class.
- A registered model with an explicit `Meta` table keeps that table name regardless of the generator.
- After `Tortoise.init` without a generator, a registered model with no explicit table that has not been initialized earlier in the same process gets the lowercased class name.
- A model initialized by an earlier init keeps its previously assigned table name when a later `Tortoise.init` passes a different generator or none.
- A call to `Tortoise.init` that passes `table_name_generator` as a keyword completes without a TypeError.
- Running the new example file directly as a script completes without error and prints both table names.
- Every model class defined in the test module receives a table name from the initialization performed in the test setup. No test model is silently skipped by model discovery, so each assertion in the test module observes a resolved name.

## Test requirements
- Add a test module in the tests directory that uses the project's `SimpleTestCase` base from `tortoise.contrib.test`.
- In the async setup method, first await the base test case's own async setup hook, then call `Tortoise.init` with an in-memory database, passing the generator as a keyword. Register the test module itself as the model source under the default app label `models`, the same label the base test configuration and the example use. The base hook must not be skipped; the test must not replace or bypass the base lifecycle. Close connections in the async teardown method, then await the base test case's async teardown hook.
- Test models must not declare an app value in their `Meta`. Model discovery skips any model whose declared app differs from the label it is registered under, and a skipped model never receives a table name, so such a model fails every assertion that reads its table name.
- Assert `db_table` on the model classes after initialization. Do not test only by calling the generator directly, and do not assert the default for a model class that is not registered with an initialized app.
- Cover one model with no explicit table (generated name) and one model with an explicit table (precedence).
- Test outcomes must not depend on test execution order. Because a model's table name is fixed on its first initialization in the process (see Workflows), a case that checks a generator-derived name and a case that checks the lowercased default must use different model classes. Do not share model classes between test classes or between cases initialized with different generator settings.
- Do not drive the event loop manually with `asyncio.run` in tests.
