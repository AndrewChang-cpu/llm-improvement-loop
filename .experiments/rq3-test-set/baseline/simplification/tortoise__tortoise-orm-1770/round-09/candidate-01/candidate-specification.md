## Goals
- Let `Tortoise.init` accept an optional callable that names registered models lacking an explicit table name. Default: lowercased class name.

## Workflows
1. `Tortoise.init` stores the table name generator, or none, after config parsing and before apps and relations initialize. Each call overwrites it, so omitting it clears it.
2. In the existing relation-initialization pass, mark each registered, uninitialized model initialized, then name it. An explicit `Meta` table name wins; otherwise use the stored generator's result, or the lowercased class name when none is stored.
3. Only model class creation clears the initialized marker. Later `Tortoise.init` calls, including the test registry reset, neither rename models nor re-invoke the generator.
4. Relation processing is unchanged.

## API contracts
- `Tortoise.init` accepts optional keyword `table_name_generator` after `routers`, default none.
- The generator receives exactly one argument, the model class, and returns a table name string.

## Module architecture
- Store the callable as a `Tortoise` class attribute of the same name, beside `apps` and `_inited`. Resolve names in the existing per-model default-assignment branch.

## Implementation constraints
- Add no per-model `Meta` option or class-creation naming path.
- Do not validate the generator or its return value; exceptions propagate.
- Use generic `typing` forms such as `Type` and `Callable`; lowercase subscripted builtins fail on Python 3.8. Changed files must pass ruff with no unused imports. Add no packages or metadata changes.

## Documentation
- Document the option in the `Tortoise.init` docstring: model argument, lowercased default, short example.
- Add a "(#1770)" bullet to the unreleased 0.21.7 "Added" list.
- Add a runnable `__main__` example: one generator, two models (one with an explicit `Meta` table, one without), printing each table name.

## Test requirements
- Add a test module using `SimpleTestCase` from `tortoise.contrib.test`.
- Setup awaits the base hook, then calls `Tortoise.init` with an in-memory database, the generator as a keyword, and this module as model source under app label `models`. Teardown closes connections, then awaits the base hook.
- Test models must not declare an app in `Meta`; models declaring another app never get a table name.
- Assert `db_table` after initialization, not just the generator output.
- Cover models without and with an explicit table, using separate classes, since names are fixed per process.
- Outcomes must not depend on test order. Do not use `asyncio.run`.
