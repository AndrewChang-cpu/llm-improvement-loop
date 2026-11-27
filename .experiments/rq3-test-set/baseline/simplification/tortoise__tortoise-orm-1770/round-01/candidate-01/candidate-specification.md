## Goals
- Let an application pass one optional callable to `Tortoise.init` that computes the table name of every registered model that has no explicit table name.
- Keep the default (the lowercased model class name) unchanged when no callable is supplied.

## Scope
- In scope: the `Tortoise.init` option, the class-level stored value on `Tortoise`, default table name resolution during initialization, the docstring, changelog entry, example, and tests.
- Out of scope: any per-model `Meta` option for table naming; any naming at model class creation; schema, query, or backend changes; changes to how an explicit `table` in `Meta` is handled.
- The pull request text describing a `Meta` attribute is superseded by the reference behavior and must not be implemented.

## Terminology
- Table name generator: an optional application callable that receives a model class and returns its table name as a string.
- Explicit table name: a non-empty table value in the model's own `Meta`. It always takes precedence.
- Default table name: the lowercased model class name.
- Initialized model: a model class whose table name was already resolved by an earlier relation-initialization pass in the same process.

## Workflows
1. `Tortoise.init` accepts the generator, or none, as an option. After the configuration is parsed (from config, config file, or db_url) and before apps are registered and relations are initialized, it stores the value on the `Tortoise` class. This happens on every call, so a call without a generator stores none and replaces any earlier value.
2. During the existing relation-initialization pass, for each registered model in each app that is not yet marked initialized:
   - Mark the model as initialized.
   - If the model has an explicit table name, keep it.
   - Otherwise, if a generator is stored, call it with the model class and assign its returned string as the table name.
   - Otherwise, assign the lowercased class name, as today.
3. Resolution happens once per model class per process. The initialized marker is set when the model class is created and is not cleared by a later `Tortoise.init` or by the app-registry reset in the test base class. A model initialized by an earlier init keeps its table name, and the generator is not re-invoked for it.
4. The same pass continues with foreign-key, one-to-one, and many-to-many processing unchanged. Models already marked initialized are skipped by the existing guard.

## Data model
- The `Tortoise` class holds one optional callable at class level, defaulting to none.
- No new per-model metadata field is added. The result goes into the model's existing table name field.

## API contracts
- `Tortoise.init` accepts an optional keyword parameter named `table_name_generator`, placed after `routers`, defaulting to none. Its type is an optional callable taking a model class and returning a string.
- `Tortoise` exposes a class attribute with the same name, holding the stored callable or none.
- The generator is invoked with exactly one argument: the model class.
- The `Meta` option set for models is unchanged.

## Module architecture
- Storage lives in the `Tortoise` class in the package initialization module, as a class-level attribute alongside the existing `apps` and `_inited`. It is assigned in `Tortoise.init` after config parsing.
- Resolution happens inside the existing per-model loop of relation initialization, in the branch that already assigns the lowercased default. That branch is the single decision point for default naming.
- Model classes and the model metaclass are not involved in naming.

## Implementation constraints
- Do not add a per-model `Meta` option, a metaclass naming path, or any table name computation at class creation.
- Do not keep a second default-name assignment. Extend the existing branch so the explicit-name check, the generator call, and the lowercased fallback form one decision.
- Do not reset model initialized markers or re-derive names for initialized models to apply a different generator in a later init.
- Do not validate the generator or its return value, and do not wrap its exceptions. They propagate out of `Tortoise.init`.
- Type annotations in every new or changed Python file, including the example and test module, use generic forms from the standard `typing` module (such as `Type` and `Callable`). Do not use builtin lowercase subscripted generics, because the project supports Python 3.8 and they fail at import there.
- Import only from the standard `typing` module for typing. Add no new packages, lockfile, or project metadata changes.

## Validation
- Every new or changed Python file (the initialization module, the example, and the test module) must pass the repository's ruff lint using the project's pyproject configuration, which applies the default rules with E501 ignored. Remove unused imports.
- The example must run without error when executed directly as a script.

## Naming
- The keyword parameter and the class attribute are both named exactly `table_name_generator`.

## Documentation
- Add a `table_name_generator` entry to the `Tortoise.init` docstring. It must state that the model class is passed, that the default is the lowercased model name when no generator is given, and give one short prefix-style example. Do not document a `Meta` option.
- Add one changelog bullet to the existing "Added" list under the unreleased version 0.21.7, citing "(#1770)" like the surrounding entries. Do not add a new heading.
- Add a runnable example file under the examples directory. It must:
  - set one generator through `Tortoise.init`;
  - define one model with no explicit table and one with an explicit `table` in `Meta`, neither setting an app value in `Meta`;
  - register the models using the `__main__` module path, as the other examples do. Do not register by the file's module name or a package path such as `examples.<name>`, which fail or register no models when run as a script;
  - print each model's resulting table name and close connections.

## Behavioral acceptance criteria
- After `Tortoise.init` with a generator, a registered model with no explicit table that was not initialized earlier in the process has the generator's return value for its class as its table name.
- A registered model with an explicit `Meta` table keeps that name regardless of the generator.
- After `Tortoise.init` without a generator, such an uninitialized model gets the lowercased class name.
- A model initialized by an earlier init keeps its table name when a later init passes a different generator or none.
- Passing `table_name_generator` as a keyword to `Tortoise.init` raises no TypeError.
- Running the example directly completes without error and prints both table names.
- Every model class defined in the test module receives a table name from the setup initialization. No test model is skipped by model discovery.

## Test requirements
- Add a test module in the tests directory using the project's `SimpleTestCase` from `tortoise.contrib.test`.
- In the async setup, first await the base class's async setup hook, then call `Tortoise.init` with an in-memory database, passing the generator as a keyword. Register the test module itself as the model source under the default app label `models`, as the base configuration and example do. Do not skip or bypass the base lifecycle. In async teardown, close connections, then await the base class's async teardown hook.
- Test models must not declare an app value in `Meta`. Model discovery skips models whose declared app differs from the registration label, and a skipped model never gets a table name.
- Assert `db_table` on the model classes after initialization. Do not test only by calling the generator directly, and do not assert the default for a model that is not registered with an initialized app.
- Cover one model with no explicit table (generated name) and one with an explicit table (precedence).
- Outcomes must not depend on execution order. Because a table name is fixed on first initialization in the process, a case checking a generated name and a case checking the lowercased default must use different model classes. Do not share model classes between test classes or between cases with different generator settings.
- Do not drive the event loop with `asyncio.run` in tests.
