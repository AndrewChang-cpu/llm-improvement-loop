## Goals
- Let `Tortoise.init` accept one optional callable that names registered models lacking an explicit table.
- Keep the lowercased class name as the default.

## Scope
- In scope: the option, its stored class value, default resolution, documentation, changelog, example, and tests.
- Out of scope: per-model `Meta` table options, naming at class creation, schema, query, and backend changes.

## Terminology
- Table name generator: the optional callable. It receives a model class and returns a table name string.
- Explicit table name: a non-empty `table` value in the model's own `Meta`. It always wins.

## Workflows
1. `Tortoise.init` stores the generator, or none, on the `Tortoise` class after config parsing and before apps are registered and relations initialized. Each call overwrites the stored value, so a call without a generator clears an earlier one.
2. In the existing relation-initialization pass, for each registered model not yet initialized:
   - Mark it initialized.
   - Keep an explicit table name.
   - Otherwise, if a generator is stored, call it with the model class and assign the returned string.
   - Otherwise, assign the lowercased class name.
3. Resolution happens once per model class per process. Only class creation clears the initialized marker, so later `Tortoise.init` calls, including the test base class's app-registry reset, never re-resolve names or re-invoke the generator.
4. Relation processing is unchanged; its existing guard skips initialized models.

## API contracts
- `Tortoise.init` accepts an optional keyword parameter `table_name_generator`, placed after `routers`, defaulting to none.
- `Tortoise` exposes a class attribute of the same name holding the stored callable or none.
- The generator receives exactly one argument, the model class. The `Meta` option set is unchanged.

## Module architecture
- Storage is a class attribute of `Tortoise` beside `apps` and `_inited`, assigned in `Tortoise.init` after config parsing.
- Resolution happens in the existing per-model loop, in the branch that assigns the lowercased default.

## Implementation constraints
- Do not add a per-model `Meta` option, a metaclass naming path, or naming at class creation.
- Do not validate the generator or its return value, or wrap its exceptions; they propagate out of `Tortoise.init`.
- Use generic `typing` forms such as `Type` and `Callable` in every new or changed Python file, including the example and tests, because builtin lowercase subscripted generics fail at import on Python 3.8. Add no packages or project metadata changes.
- Every new or changed Python file must pass the repository ruff lint (pyproject configuration, E501 ignored) with no unused imports.

## Documentation
- Add a `table_name_generator` entry to the `Tortoise.init` docstring: the generator receives the model class, the default is the lowercased model name, and one short prefix-style example.
- Add one bullet to the existing "Added" list under unreleased version 0.21.7, citing "(#1770)" like surrounding entries.
- Add a runnable example under the examples directory. It sets one generator through `Tortoise.init`, defines one model without an explicit table and one with an explicit `Meta` table (no app values), registers models via the `__main__` module path (package paths register nothing when run as a script), and prints each table name, closes connections, and runs without error.

## Behavioral acceptance criteria
- After `Tortoise.init` with a generator, a registered, not-yet-initialized model without an explicit table gets the generator's return value for its class.
- A registered model with an explicit `Meta` table keeps it regardless of the generator.
- After `Tortoise.init` without a generator, such a model gets the lowercased class name.
- A model initialized by an earlier init keeps its name when a later `Tortoise.init` passes a different generator or none.
- Passing `table_name_generator` as a keyword completes without a TypeError.

## Test requirements
- Add a test module in the tests directory using the `SimpleTestCase` base from `tortoise.contrib.test`.
- Async setup awaits the base setup hook, then calls `Tortoise.init` with an in-memory database, the generator as a keyword, and the test module as the model source under the default app label `models`. Async teardown closes connections, then awaits the base teardown hook.
- Test models must not declare an app value in `Meta`; models whose declared app differs from the registered label get no table name.
- Assert `db_table` on model classes after initialization, not just the generator's direct output.
- Cover one model without an explicit table and one with an explicit table (precedence).
- Outcomes must not depend on test order. Generator-derived and lowercased-default cases must use different model classes, since a name is fixed on first initialization per process.
- Do not drive the event loop with `asyncio.run` in tests.
