## Goals
- Let an application pass one optional callable to `Tortoise.init` that computes the table name for every registered model without an explicit table name.
- Keep the lowercased class name default when no callable is supplied.

## Scope
- In scope: the `Tortoise.init` option, the stored class-level value, default-name resolution during initialization, documentation, changelog, an example, and tests.
- Out of scope: any per-model `Meta` option for table naming; naming at class creation; schema, query, or backend changes; changes to explicit `Meta` table handling. The pull request text describing a `Meta` attribute is superseded and must not be implemented.

## Terminology
- Table name generator: the optional callable that receives a model class and returns a string.
- Explicit table name: a non-empty `table` value in the model's own `Meta`. It always takes precedence.
- Default table name: the lowercased model class name.
- Initialized model: a model whose table name was resolved by an earlier relation-initialization pass in this process.

## Workflows
1. `Tortoise.init` accepts the generator as an option. After configuration is parsed (from config, config file, or db_url) and before apps are registered and relations initialized, it stores the value on the `Tortoise` class. This runs on every call, so a call without a generator stores none and replaces any earlier value.
2. During the existing relation-initialization pass, for each registered model in each app not yet marked initialized:
   - Mark the model as initialized.
   - If it has an explicit table name, keep it.
   - Otherwise, if a generator is stored, call it with the model class and assign the returned string.
   - Otherwise, assign the lowercased class name, as today.
3. Resolution happens once per model class per process. The initialized marker is cleared only when the model class is created. A later `Tortoise.init`, and the app-registry reset in the test base class, do not clear it. A model initialized earlier keeps its name, and the generator is not re-invoked for it.
4. The rest of the pass (foreign-key, one-to-one, and many-to-many processing) is unchanged. Models already marked initialized are skipped by the existing guard.

## Data model
- The `Tortoise` class holds one optional callable at class level, defaulting to none.
- No new per-model field. The result goes into the model's existing table name field.

## API contracts
- `Tortoise.init` accepts an optional keyword parameter `table_name_generator` after `routers`, defaulting to none. Its type is an optional callable taking a model class and returning a string.
- `Tortoise` exposes a class attribute of the same name holding the stored callable or none.
- The generator is called with exactly one argument: the model class.
- The `Meta` option set is unchanged.

## Module architecture
- Storage lives in the `Tortoise` class in the package initialization module, alongside the existing class-level attributes `apps` and `_inited`. Assignment happens in `Tortoise.init` after config parsing.
- Resolution happens inside the existing per-model loop in relation initialization, in the same branch that assigns the lowercased default. That branch is the single decision point. Model classes and the metaclass are not involved.

## Implementation constraints
- Do not add a `Meta` option, a metaclass naming path, or name computation at class creation.
- Do not keep a second default-name assignment. Extend the existing branch so the explicit-name check, generator call, and lowercased fallback form one decision.
- Reset the stored generator on every init call, including to none when omitted.
- Do not reset initialized markers or re-derive names for already initialized models to apply a different generator.
- Do not validate the generator or its return value, and do not wrap its exceptions. They propagate out of `Tortoise.init`.
- In every new or changed Python file (including the example and test module), use standard `typing` generic names such as `Type` and `Callable`, not builtin lowercase subscripted forms, because the project supports Python 3.8. Import only from the standard typing module. No new packages, lockfile, or project metadata changes.

## Validation
- Every new or changed Python file (initialization module, example, test module) must pass the repository's ruff lint using the pyproject configuration, which applies default rules with E501 ignored. Remove unused imports.
- The example must run without error when executed directly as a script, as its docstring documents.

## Naming
- The keyword parameter and the class attribute are both named exactly `table_name_generator`.

## Documentation
- Add a `table_name_generator` entry to the `Tortoise.init` docstring. State the argument passed (the model class), that the default is the lowercased model name when none is given, and give one short prefix-style example. Do not document a `Meta` option.
- Add one bullet to the existing "Added" list under unreleased version 0.21.7, citing "(#1770)" like the surrounding entries. Do not add a heading.
- Add a runnable example under the examples directory that:
  - sets one generator through `Tortoise.init`;
  - defines one model with no explicit table and one with an explicit `table` in `Meta`, neither setting an app in `Meta`;
  - registers models using the `__main__` module path, as other examples do. Do not use the file's own module name or `examples.<name>`, which fail or register no models when run as a script;
  - prints each model's table name and closes connections.

## Behavioral acceptance criteria
- After `Tortoise.init` with a generator, a registered model without an explicit table that was not initialized earlier in this process has the generator's return value as its table name.
- A model with an explicit `Meta` table keeps it regardless of the generator.
- After `Tortoise.init` without a generator, such a model gets the lowercased class name.
- A model initialized by an earlier init keeps its name when a later init passes a different generator or none.
- Passing `table_name_generator` as a keyword raises no TypeError.
- Running the example directly completes without error and prints both table names.
- Every model class in the test module receives a table name during test setup. No test model is skipped by discovery.

## Test requirements
- Add a test module in the tests directory using `SimpleTestCase` from `tortoise.contrib.test`.
- In async setup, first await the base class's async setup, then call `Tortoise.init` with an in-memory database, passing the generator as a keyword. Register the test module itself as the model source under the default app label `models`. Do not skip or replace the base lifecycle. In async teardown, close connections, then await the base class's async teardown.
- Test models must not declare an app in `Meta`. Discovery skips models whose declared app differs from the registration label, so such models never get a table name.
- Assert `db_table` on model classes after initialization. Do not only call the generator directly, and do not assert the default for a model not registered with an initialized app.
- Cover one model with no explicit table (generated name) and one with an explicit table (precedence).
- Outcomes must not depend on test order. Because a name is fixed at first initialization per process, a generator-derived check and a lowercased-default check must use different model classes. Do not share model classes between test classes or between cases with different generator settings.
- Do not drive the event loop with `asyncio.run` in tests.
