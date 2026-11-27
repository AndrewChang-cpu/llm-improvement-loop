## Goals
- Let an application pass one optional callable to `Tortoise.init` that computes the table name of each registered model lacking an explicit table name. Otherwise, the default stays the lowercased class name.

## Scope
- In scope: the `Tortoise.init` option, its stored value, default resolution, documentation, changelog, example, and tests.
- Out of scope: per-model `Meta` table options, class-creation naming, schema, query, and backend changes.

## Terminology
- Table name generator: the optional callable. It receives a model class and returns a table name string.
- Explicit table name: a non-empty `table` value in the model's own `Meta`. It always takes precedence.

## Workflows
1. `Tortoise.init` stores the generator, or none, on the `Tortoise` class after config parsing and before apps and relations are initialized. Each call overwrites the stored value.
2. In the existing relation-initialization pass, for each registered, not-yet-initialized model: mark it initialized; keep an explicit table name; otherwise assign the generator's return value when one is stored, or the lowercased class name when none is.
3. Resolution happens once per model class per process. Only model class creation clears the initialized marker, so later `Tortoise.init` calls, including the test base class's app-registry reset, neither re-resolve names nor re-invoke the generator.
4. Foreign-key, one-to-one, and many-to-many processing is unchanged; its existing guard skips initialized models.

## API contracts
- `Tortoise.init` accepts an optional keyword parameter `table_name_generator`, placed after `routers`, defaulting to none.
- `Tortoise` exposes a class attribute of the same name holding the stored callable or none.
- The generator receives exactly one argument, the model class.

## Module architecture
- Store the callable as a `Tortoise` class attribute in the package initialization module, beside `apps` and `_inited`.
- Resolve names in the existing per-model branch that assigns the lowercased default.

## Implementation constraints
- Add no per-model `Meta` option, metaclass naming path, or class-creation naming.
- Do not validate the generator or its return value; exceptions propagate out of `Tortoise.init`.
- Use generic `typing` forms such as `Type` and `Callable` in new or changed Python files, since lowercase subscripted builtins fail on Python 3.8. Add no packages or project metadata changes.
- New or changed Python files must pass the repository's ruff lint.

## Documentation
- Add a `table_name_generator` entry to the `Tortoise.init` docstring: the generator receives the model class, the default is the lowercased model name, and one short example.
- Add one bullet citing "(#1770)" to the existing "Added" list under unreleased version 0.21.7. Add no heading.
- Add a runnable example under the examples directory that sets one generator through `Tortoise.init`, defines one model without an explicit table and one with an explicit `table` (neither declaring an app value), registers models via the `__main__` module path, prints each table name, closes connections, and runs without error when executed directly.

## Behavioral acceptance criteria
- After `Tortoise.init` with a generator, a registered, not-yet-initialized model without an explicit table gets the generator's return value.
- A registered model with an explicit `Meta` table keeps it regardless of the generator.
- After `Tortoise.init` without a generator, such a model gets the lowercased class name.
- A model initialized by an earlier init keeps its name when a later call passes a different generator or none.
- Passing `table_name_generator` as a keyword raises no TypeError.

## Test requirements
- Add a test module in the tests directory using `SimpleTestCase` from `tortoise.contrib.test`.
- Async setup awaits the base setup hook, then calls `Tortoise.init` with an in-memory database, the generator as a keyword, and this module as the model source under app label `models`. Async teardown closes connections, then awaits the base teardown hook.
- Test models must not declare an app value in `Meta`; models whose declared app differs from the label never get a table name.
- Assert `db_table` on model classes after initialization, not only the generator's direct output.
- Cover one model without an explicit table and one with an explicit table.
- Outcomes must not depend on test order. Generator-derived and default-name cases must use different model classes, since names are fixed on first initialization.
- Do not use `asyncio.run` in tests.
