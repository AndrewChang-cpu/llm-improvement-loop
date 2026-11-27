## Goals
- Add optional `Tortoise.init` table name generator: a callable taking a model class and returning a table name.

## Scope
- Out of scope: per-model `Meta` options, class-creation naming, schema, query, backends.

## Workflows
1. `Tortoise.init` stores the generator, or none, after config parsing, before apps and relations initialize. Each call overwrites it; omitting it clears it.
2. In the relation-initialization pass, mark each registered uninitialized model initialized, then name it. An explicit `Meta` table name wins; else the stored generator result; else the lowercased class name.
3. Only model class creation clears the initialized marker. Later `Tortoise.init` calls, including the test registry reset, neither rename models nor re-invoke the generator.

## API contracts
- `Tortoise.init` accepts optional keyword `table_name_generator` after `routers`, default none.
- The generator takes exactly one argument: the model class.

## Module architecture
- Store the callable as a `Tortoise` class attribute beside `apps` and `_inited`. Resolve names in the existing per-model default-assignment branch.

## Implementation constraints
- Do not validate the generator or its return value; exceptions propagate.
- Use generic `typing` forms like `Type` and `Callable`; lowercase subscripted builtins fail on Python 3.8. Changed files must pass ruff without unused imports; add no packages or metadata.

## Documentation
- Document the option with a short example in the `Tortoise.init` docstring.
- Add a "(#1770)" bullet to the "Added" list under unreleased 0.21.7.
- Add a runnable `__main__` example: one generator; two models without an app, one with an explicit `Meta` table; print each table name; close connections.

## Test requirements
- Add a test module using `SimpleTestCase` from `tortoise.contrib.test`.
- Setup awaits the base hook, then calls `Tortoise.init` with an in-memory database, the generator as keyword, and this module under app label `models`. Teardown closes connections, then awaits the base hook.
- Test models must not declare an app in `Meta`; models declaring another app never get a table name.
- Assert `db_table` after initialization, not only generator output.
- Cover models without and with an explicit table in separate classes, since names are fixed per process.
- Outcomes must not depend on test order. Do not use `asyncio.run`.
