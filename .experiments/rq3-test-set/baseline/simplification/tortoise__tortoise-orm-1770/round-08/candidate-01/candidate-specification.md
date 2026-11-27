## Goals
- Let an application pass one optional callable to `Tortoise.init` naming the table of each registered model lacking an explicit table name. Without it, use the lowercased class name.

## Scope
- In scope: the `Tortoise.init` option, default resolution, documentation, changelog, example, and tests.
- Out of scope: schema, query, and backend changes, and per-model `Meta` table options.

## Terminology
- Table name generator: the optional callable, receiving a model class and returning a table name string.
- Explicit table name: non-empty `table` in the model's own `Meta`; it always wins.

## Workflows
1. `Tortoise.init` stores the generator, or none, after config parsing and before apps are registered and relations are initialized. Each call overwrites it, so omitting it clears it.
2. In the existing relation pass, each registered, uninitialized model is marked initialized, then named: explicit table name, else generator result if stored, else lowercased class name.
3. Each model is named once per process. Later `Tortoise.init` calls, including the test registry reset, never rename models or re-invoke the generator.
4. Foreign-key, one-to-one, and many-to-many processing is unchanged.

## API contracts
- `Tortoise.init` accepts an optional keyword `table_name_generator` after `routers`, defaulting to none.
- `Tortoise` has a same-named class attribute holding the stored callable or none.
- The generator receives exactly one argument, the model class.

## Module architecture
- Store the callable as a `Tortoise` class attribute beside `apps` and `_inited`; resolve names in the existing per-model default branch.

## Implementation constraints
- Add no per-model `Meta` option or class-creation naming. Do not validate the generator or its return value; exceptions propagate.
- Use `typing` forms such as `Type` and `Callable` in changed Python files; lowercase subscripted builtins fail on Python 3.8. Add no packages or metadata.
- Changed Python files pass ruff with no unused imports.

## Documentation
- Document the option in the `Tortoise.init` docstring: model-class argument, lowercased default, one short example.
- Add a "(#1770)" bullet to the "Added" list under unreleased version 0.21.7.
- Add a runnable example: one generator, one model without and one with an explicit `Meta` table, neither declaring an app, registered via the `__main__` module, printing each table name, then closing connections.

## Test requirements
- Add a test module using `SimpleTestCase` from `tortoise.contrib.test`.
- Async setup awaits the base setup, then calls `Tortoise.init` with an in-memory database, the generator as a keyword, and this module as model source under app label `models`. Async teardown closes connections, then awaits the base teardown.
- Test models must not declare an app in `Meta`; models declaring another app never get a table name.
- Assert `db_table` after initialization, not just the generator output.
- Cover models with and without an explicit table using separate classes, since names are fixed per process.
- Outcomes must not depend on test order. Do not use `asyncio.run`.
