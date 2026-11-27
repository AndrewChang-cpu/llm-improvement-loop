## Goals
- Let `Tortoise.init` accept an optional table name generator: a callable taking a model class and returning a table name. Out of scope: per-model `Meta` options, class-creation naming, schema, query, backends.

## Workflows
1. `Tortoise.init` stores the generator, or none, after config parsing and before apps and relations initialize. Each call overwrites it, so omitting it clears it.
2. In the existing relation-initialization pass, mark each registered, uninitialized model initialized, then name it: an explicit `Meta` table wins; else the generator result; else the lowercased class name.
3. Only model class creation clears the initialized marker; later `Tortoise.init` calls, including the test registry reset, neither rename models nor re-invoke the generator.

## API contracts
- `Tortoise.init` accepts optional keyword `table_name_generator` after `routers`, default none.
- The generator takes one argument: the model class.

## Module architecture
- Store the callable as a `Tortoise` class attribute beside `apps` and `_inited`; resolve names in the per-model default-assignment branch.

## Implementation constraints
- Do not validate the generator or its return value; exceptions propagate.
- Use generic `typing` forms such as `Type` and `Callable`; lowercase subscripted builtins fail on Python 3.8. Changed files must pass ruff; add no package or metadata changes.

## Documentation
- Document the option in the `Tortoise.init` docstring with a short example.
- Add a "(#1770)" bullet under unreleased 0.21.7 "Added".
- Add a runnable `__main__` example: one generator, two app-less models (one with an explicit `Meta` table), printing each table name and closing connections.

## Test requirements
- Add a test module using `SimpleTestCase` from `tortoise.contrib.test`.
- Setup awaits the base hook, then calls `Tortoise.init` with an in-memory database, the generator keyword, and this module under app label `models`. Teardown closes connections, then awaits the base hook.
- Test models declare no app in `Meta`; models declaring another app never get a table name.
- Assert `db_table` after initialization, not only generator output.
- Use separate classes for models without and with an explicit table, since names are fixed per process.
- Outcomes must not depend on test order; do not use `asyncio.run`.
