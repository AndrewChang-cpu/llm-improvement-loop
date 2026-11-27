## Goals
- Let an application pass one optional callable to `Tortoise.init` that computes the table name of each registered model without an explicit table name.
- Keep the lowercased class name as the default when no callable is supplied.

## Scope
- In scope: the `Tortoise.init` option, its class-level stored value, default resolution during initialization, documentation, changelog, an example, and tests.
- Out of scope: any per-model `Meta` table-naming option, naming at class creation, schema, query, or backend changes, and explicit `Meta` table handling.
- The pull request text describing a `Meta` attribute is superseded and must not be implemented.

## Terminology
- Table name generator: optional callable receiving a model class and returning its table name string.
- Explicit table name: non-empty `table` in the model's own `Meta`. It always wins.
- Initialized model: a model class whose table name was resolved by an earlier relation-initialization pass in this process.

## Workflows
1. `Tortoise.init` accepts the generator or none. After configuration is parsed (from config, config file, or db_url) and before apps are registered and relations initialized, it stores the value on `Tortoise`. Every call overwrites the stored value, so omitting the generator stores none.
2. During the existing relation-initialization pass, for each registered model in each app not yet initialized:
   - Mark it initialized.
   - Keep an explicit table name.
   - Otherwise, if a generator is stored, call it with the model class and assign the returned string.
   - Otherwise, assign the lowercased class name, as today.
3. Resolution happens once per model class per process. The initialized marker is cleared only when the model class is created. Later `Tortoise.init` calls, including the test base class's app-registry reset, do not clear it. An initialized model keeps its name under any later generator, and the generator is not re-invoked for it.
4. Foreign-key, one-to-one, and many-to-many processing in the same pass is unchanged; its existing guard skips initialized models.

## Data model
- `Tortoise` holds one optional callable at class level, defaulting to none.
- No new per-model metadata. Results go into the existing table name field.

## API contracts
- `Tortoise.init` accepts an optional keyword parameter `table_name_generator`, placed after `routers`, defaulting to none. It is an optional callable taking a model class and returning a string.
- `Tortoise` exposes a class attribute of the same name holding the stored callable or none.
- The generator is called with exactly one argument, the model class.
- The model `Meta` option set is unchanged.

## Module architecture
- Storage is a class-level attribute of `Tortoise` in the package's initialization module, alongside `apps` and `_inited`, assigned in `Tortoise.init` after config parsing.
- Resolution happens inside the existing per-model loop of relation initialization, in the branch that assigns the lowercased default. That branch is the single naming decision point.
- Model classes and the model metaclass are not involved.

## Implementation constraints
- Do not add a per-model `Meta` option, a metaclass naming path, or name computation at class creation.
- Do not keep a second default assignment. Extend the existing branch so the explicit check, generator call, and lowercased fallback form one decision.
- Do not reset initialized markers or re-derive names for initialized models.
- Do not validate the generator or its return value, and do not wrap its exceptions; they propagate out of `Tortoise.init`.
- Every new or changed Python file, including the example and test module, uses generic forms from the standard `typing` module (such as `Type` and `Callable`). Builtin lowercase subscripted generics fail at import on Python 3.8, which the project supports.
- Typing imports come only from `typing`. Add no packages, lockfile, or project metadata changes.

## Validation
- Every new or changed Python file passes the repository's ruff lint with the project's pyproject configuration (default rules, E501 ignored). Remove unused imports.
- The example runs without error when executed directly as a script.

## Documentation
- Add a `table_name_generator` entry to the `Tortoise.init` docstring: the generator receives the model class, the default is the lowercased model name when none is given, and include one short prefix-style example. Do not document a `Meta` option.
- Add one bullet to the existing "Added" list under unreleased version 0.21.7, citing "(#1770)" like surrounding entries. Add no heading.
- Add a runnable example under the examples directory that:
  - sets one generator through `Tortoise.init`;
  - defines one model with no explicit table and one with an explicit `table` in `Meta`, with no app value in either `Meta`;
  - registers models using the `__main__` module path, as other examples do. Do not use the file's own module name or a package path such as `examples.<name>`, which fail or register no models when run as a script;
  - prints each model's table name and closes connections.

## Behavioral acceptance criteria
- After `Tortoise.init` with a generator, a registered, not-yet-initialized model without an explicit table gets the generator's return value for its class.
- An explicit `Meta` table is kept regardless of the generator.
- After `Tortoise.init` without a generator, such a model gets the lowercased class name.
- A model initialized earlier keeps its name when a later init passes a different generator or none.
- Passing `table_name_generator` as a keyword completes without TypeError.
- Running the example directly prints both table names without error.
- Every test model receives a name from setup initialization. None is skipped by discovery.

## Test requirements
- Add a test module in the tests directory using the `SimpleTestCase` base from `tortoise.contrib.test`.
- Async setup awaits the base class's setup hook first, then calls `Tortoise.init` with an in-memory database and the generator passed as a keyword. Register the test module as the model source under the default app label `models`. Async teardown closes connections, then awaits the base class's teardown hook.
- Test models must not declare an app value in `Meta`. Discovery skips models whose declared app differs from the registered label, and a skipped model never gets a table name.
- Assert `db_table` on model classes after initialization. Do not only call the generator directly.
- Cover one model with no explicit table (generated name) and one with an explicit table (precedence).
- Outcomes must not depend on test order. Because a name is fixed on first initialization per process, generator-derived and lowercased-default cases must use different model classes, and no model class is shared between test classes or between cases with different generator settings.
- Do not drive the event loop with `asyncio.run` in tests.
