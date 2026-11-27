## Goals
- Let an application pass one optional callable to `Tortoise.init` that computes the table name of every registered model that has no explicit table name.
- Keep the default (the lowercased model class name) unchanged when no callable is supplied.

## Scope
- In scope: the `Tortoise.init` option, its stored class-level value, default table name resolution during Tortoise initialization, documentation, changelog entry, an example, and tests.
- Out of scope: any per-model `Meta` option for table naming, naming at model class creation, schema, query, or backend changes, and changes to explicit `Meta` table handling.
- The pull request text describing a `Meta` attribute is superseded by the reference behavior and must not be implemented.

## Terminology
- Table name generator: an optional application callable that receives a model class and returns its table name as a string.
- Explicit table name: a non-empty `table` value declared in the model's own `Meta`. It always takes precedence.
- Default table name: the lowercased model class name.
- Initialized model: a model class whose table name was already resolved by an earlier relation-initialization pass in the same process.

## Workflows
1. `Tortoise.init` accepts the generator (or none). After configuration is parsed (from config, config file, or db_url) and before apps are registered and relations are initialized, it stores the value on the `Tortoise` class. This happens on every call, so a call without a generator stores none and replaces any earlier value.
2. During the existing relation-initialization pass, for each registered model in each app that is not yet marked initialized:
   - Mark the model as initialized.
   - If the model has an explicit table name, keep it.
   - Otherwise, if a generator is stored, call it with the model class and assign its returned string.
   - Otherwise, assign the lowercased class name, as today.
3. Resolution is one-time per model class per process. The initialized marker is cleared only when the model class is created. A later `Tortoise.init`, including the app-registry reset in the test base class, does not clear it. A model initialized earlier keeps its name whatever generator a later init passes, and the generator is not re-invoked for it.
4. Foreign-key, one-to-one, and many-to-many processing in the same pass stays unchanged. The existing guard skips initialized models.

## Data model
- The `Tortoise` class holds one optional callable at class level, defaulting to none.
- No new per-model metadata field. Results go into the model's existing table name field.

## API contracts
- `Tortoise.init` accepts an optional keyword parameter named `table_name_generator`, placed after `routers`, defaulting to none. Its type is an optional callable taking a model class and returning a string.
- `Tortoise` exposes a class attribute with the same exact name, holding the stored callable or none.
- The generator is called with exactly one argument: the model class.
- The model `Meta` option set is unchanged.

## Module architecture
- Storage lives in the `Tortoise` class in the package's initialization module, as a class-level attribute alongside `apps` and `_inited`. It is assigned in `Tortoise.init` after config parsing.
- Resolution happens inside the existing per-model loop in relation initialization, in the same branch that assigns the lowercased default. That branch is the single decision point for naming.
- Model classes and the model metaclass are not involved in naming.

## Implementation constraints
- Do not add a per-model `Meta` option, a metaclass naming path, or table name computation at class creation.
- Do not keep a second default-name assignment. Extend the existing branch so the explicit-name check, the generator call, and the lowercased fallback form one decision.
- Reset the stored generator on every init call, including to none when omitted.
- Do not reset initialized markers or re-derive names for already initialized models to apply a later generator.
- Do not validate the generator or its return value, and do not wrap its exceptions. Exceptions propagate out of `Tortoise.init`.
- Every new or changed Python file, including the example and test module, uses generic forms from the standard `typing` module (such as `Type` and `Callable`). Builtin lowercase subscripted generics fail at import on Python 3.8, which the project supports.
- Typing imports come only from the standard `typing` module. No new packages, lockfile, or project metadata changes.

## Validation
- Every new or changed Python file must pass the repository's ruff lint with the project's pyproject configuration, which uses the default rules with E501 ignored. Remove unused imports.
- The example must run without error when executed directly as a script.

## Documentation
- Add a `table_name_generator` parameter entry to the `Tortoise.init` docstring. State that the generator receives the model class, that the default is the lowercased model name when none is given, and give one short prefix-style example. Do not document a per-model `Meta` option.
- Add one bullet to the existing "Added" list under the current unreleased version 0.21.7, citing "(#1770)" like the surrounding entries. Do not add a heading.
- Add a runnable example under the examples directory. It must:
  - set one generator through `Tortoise.init`;
  - define one model with no explicit table and one with an explicit `table` in `Meta`, with no app value in either `Meta`;
  - register models using the `__main__` module path, as other examples do. Do not use the file's own module name or a package path such as `examples.<name>`, which fail or register no models when run as a script;
  - print each model's resulting table name and close connections.

## Behavioral acceptance criteria
- After `Tortoise.init` with a generator, a registered, not-yet-initialized model with no explicit table gets the generator's return value for its class.
- A registered model with an explicit `Meta` table keeps it regardless of the generator.
- After `Tortoise.init` without a generator, a registered, not-yet-initialized model with no explicit table gets the lowercased class name.
- A model initialized by an earlier init keeps its name when a later `Tortoise.init` passes a different generator or none.
- Passing `table_name_generator` as a keyword completes without a TypeError.
- Running the example directly completes without error and prints both table names.
- Every model class in the test module receives a name from the setup initialization. No test model is skipped by discovery, so every assertion observes a resolved name.

## Test requirements
- Add a test module in the tests directory using the `SimpleTestCase` base from `tortoise.contrib.test`.
- The async setup first awaits the base class's async setup hook, then calls `Tortoise.init` with an in-memory database and the generator passed as a keyword. Register the test module as the model source under the default app label `models`. Do not skip or replace the base lifecycle. The async teardown closes connections, then awaits the base class's async teardown hook.
- Test models must not declare an app value in `Meta`. Discovery skips models whose declared app differs from the registered label, and a skipped model never gets a table name.
- Assert `db_table` on model classes after initialization. Do not only call the generator directly, and do not assert the default for a class not registered with an initialized app.
- Cover one model with no explicit table (generated name) and one with an explicit table (precedence).
- Outcomes must not depend on test order. Since a name is fixed on first initialization per process, a generator-derived case and a lowercased-default case must use different model classes. Do not share model classes between test classes or between cases with different generator settings.
- Do not drive the event loop with `asyncio.run` in tests.
