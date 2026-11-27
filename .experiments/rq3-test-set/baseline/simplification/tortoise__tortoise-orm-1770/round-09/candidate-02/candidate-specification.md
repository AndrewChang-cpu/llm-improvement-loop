## Goals
- Let `Tortoise.init` accept an optional callable that names each registered model lacking an explicit table name. Default: lowercased class name.

## Scope
- Out of scope: per-model `Meta` options, class-creation naming, schema, query, and backend changes.

## Terminology
- Table name generator: the optional callable. It takes a model class and returns a table name string.

## Workflows
1. `Tortoise.init` stores the generator, or none, after config parsing and before apps and relations initialize. Each call overwrites it.
2. In the existing relation-initialization pass, mark each registered, uninitialized model initialized, then name it. Explicit `Meta` table names win; otherwise use the generator result, or the lowercased class name.
3. Only model class creation clears the initialized marker. Later `Tortoise.init` calls, including the test registry reset, never rename models or re-invoke the generator.
4. Foreign-key, one-to-one, and many-to-many processing is unchanged.

## API contracts
- `Tortoise.init` accepts optional keyword `table_name_generator` after `routers`, defaulting to none. The generator receives one argument, the model class.

## Module architecture
- Store the callable as a `Tortoise` class attribute beside `apps` and `_inited`. Resolve names in the existing per-model default-assignment branch.

## Implementation constraints
- Do not validate the generator or its return value; exceptions propagate.
- Use generic `typing` forms such as `Type` and `Callable`, since lowercase subscripted builtins fail on Python 3.8. Changed files must pass ruff. Add no packages or metadata changes.

## Documentation
- Document the option in the `Tortoise.init` docstring with a short example.
- Add a "(#1770)" bullet to the "Added" list under unreleased version 0.21.7.
- Add a runnable `__main__` example: one generator, two models (one with an explicit `Meta` table, one without), printing each table name.

## Test requirements
- Add a test module using `SimpleTestCase` from `tortoise.contrib.test`.
- Async setup awaits the base hook, then calls `Tortoise.init` with an in-memory database, the generator as a keyword, and this module as model source under app label `models`. Async teardown closes connections, then awaits the base hook.
- Test models must not declare an app; models declaring another app never get a table name.
- Assert `db_table`, not just the generator's output.
- Use separate classes for models without and with an explicit table, since names are fixed per process.
- Outcomes must not depend on test order. Do not use `asyncio.run`.
