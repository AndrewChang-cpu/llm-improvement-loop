## Goals
- Let an application pass one optional callable to `Tortoise.init` that computes the table name of each registered model without an explicit table name.
- Keep the lowercased model class name as the default when no callable is supplied.

## Scope
- In scope: the `Tortoise.init` option, its stored class-level value, default resolution, documentation, changelog entry, example, and tests.
- Out of scope: per-model `Meta` table options, naming at class creation, schema, query, or backend changes. Do not implement the pull request's `Meta` attribute; the reference behavior supersedes it.

## Terminology
- Table name generator: the optional callable. It receives a model class and returns a table name string.
- Explicit table name: a non-empty `table` value in the model's own `Meta`. It always takes precedence.
- Initialized model: a model whose table name was already resolved in the same process.

## Workflows
1. `Tortoise.init` stores the generator (or none) on the `Tortoise` class after configuration is parsed and before apps are registered and relations are initialized. Every call overwrites the stored value, so a call without a generator clears an earlier one.
2. In the existing relation-initialization pass, for each registered model not yet marked initialized:
   - Mark the model as initialized.
   - Keep an explicit table name.
   - Otherwise, if a generator is stored, call it with the model class and assign its returned string.
   - Otherwise, assign the lowercased class name, as today.
3. Resolution happens once per model class per process. Only model class creation clears the initialized marker, so a later `Tortoise.init`, including the test base class's app-registry reset, does not re-resolve names. The generator is never re-invoked for an initialized model.
4. Foreign-key, one-to-one, and many-to-many processing in the same pass is unchanged; its existing guard skips initialized models.

## API contracts
- `Tortoise.init` accepts an optional keyword parameter `table_name_generator`, placed after `routers`, defaulting to none. Its value is an optional callable taking a model class and returning a string.
- `Tortoise` exposes a class attribute of the same name holding the stored callable or none.
- The generator receives exactly one argument, the model class. The model `Meta` option set is unchanged.

## Module architecture
- Storage is a class attribute of `Tortoise` in the package initialization module, alongside `apps` and `_inited`, assigned in `Tortoise.init` after config parsing.
- Resolution happens in the existing per-model loop, in the branch that assigns the lowercased default. That branch is the single naming decision point.

## Implementation constraints
- Do not add a per-model `Meta` option, a metaclass naming path, or naming at class creation.
- Do not validate the generator or its return value, and do not wrap its exceptions; they propagate out of `Tortoise.init`.
- Every new or changed Python file, including the example and test module, uses generic `typing` forms such as `Type` and `Callable`, because builtin lowercase subscripted generics fail at import on Python 3.8. Add no packages, lockfile, or project metadata changes.
- Every new or changed Python file must pass the repository's ruff lint with the project's pyproject configuration (default rules, E501 ignored). Remove unused imports.

## Documentation
- Add a `table_name_generator` entry to the `Tortoise.init` docstring. State that the generator receives the model class, that the default is the lowercased model name, and give one short prefix-style example. Do not document a `Meta` option.
- Add one bullet to the existing "Added" list under unreleased version 0.21.7, citing "(#1770)" like surrounding entries. Add no heading.
- Add a runnable example under the examples directory that:
  - sets one generator through `Tortoise.init`;
  - defines one model without an explicit table and one with an explicit `table` in `Meta`, with no app value in either;
  - registers models using the `__main__` module path, as other examples do; package paths such as `examples.<name>` fail or register no models when run as a script;
  - prints each model's table name, closes connections, and runs without error when executed directly.

## Behavioral acceptance criteria
- After `Tortoise.init` with a generator, a registered, not-yet-initialized model without an explicit table gets the generator's return value for its class.
- A registered model with an explicit `Meta` table keeps it regardless of the generator.
- After `Tortoise.init` without a generator, a registered, not-yet-initialized model without an explicit table gets the lowercased class name.
- A model initialized by an earlier init keeps its name when a later `Tortoise.init` passes a different generator or none.
- Passing `table_name_generator` as a keyword completes without a TypeError.

## Test requirements
- Add a test module in the tests directory using the `SimpleTestCase` base from `tortoise.contrib.test`.
- Async setup awaits the base setup hook, then calls `Tortoise.init` with an in-memory database, the generator passed as a keyword, and the test module as the model source under the default app label `models`. Async teardown closes connections, then awaits the base teardown hook.
- Test models must not declare an app value in `Meta`. Discovery skips models whose declared app differs from the registered label, and a skipped model never gets a table name.
- Assert `db_table` on model classes after initialization, not just the generator's direct output.
- Cover one model without an explicit table and one with an explicit table (precedence).
- Outcomes must not depend on test order. Generator-derived and lowercased-default cases must use different model classes, since a name is fixed on first initialization per process.
- Do not drive the event loop with `asyncio.run` in tests.
