## Goals
- Let `Tortoise.init` accept an optional table name generator: a callable taking a model class and returning a table name string. It names each registered model lacking an explicit table name; default: lowercased class name.

## Scope
- In scope: option, default resolution, docs, changelog, example, tests. Out of scope: per-model `Meta` options, class-creation naming, schema, query, backends.

## Workflows
1. `Tortoise.init` stores the generator, or none, after config parsing, before apps and relations initialize. Each call overwrites it, so omitting it clears it.
2. In the existing relation-initialization pass, mark each registered, uninitialized model initialized, then name it. An explicit `Meta` table name wins; else use the stored generator result, else the lowercased class name.
3. Only model class creation clears the initialized marker; later `Tortoise.init` calls, including the test registry reset, neither rename models nor re-invoke the generator.
4. Relation processing is unchanged.

## API contracts
- `Tortoise.init` accepts optional keyword `table_name_generator` after `routers`, defaulting to none.
- The generator takes exactly one argument: the model class.

## Module architecture
- Store the callable as a `Tortoise` class attribute beside `apps` and `_inited`. Resolve names in the existing per-model default-assignment branch.

## Implementation constraints
- Do not validate the generator or its return value; exceptions propagate.
- Use generic `typing` forms such as `Type` and `Callable`; lowercase subscripted builtins fail on Python 3.8. Changed files must pass ruff with no unused imports. Add no packages or metadata changes.

## Documentation
- Document the option in the `Tortoise.init` docstring with a short example.
- Add a "(#1770)" bullet to the "Added" list under unreleased version 0.21.7.
- Add a runnable `__main__` example: one generator; two models, one without and one with an explicit `Meta` table, neither declaring an app; print each table name; close connections.

## Test requirements
- Add a test module with `SimpleTestCase` from `tortoise.contrib.test`.
- Setup awaits the base hook, then calls `Tortoise.init` with an in-memory database, the generator as a keyword, and this module as model source under app label `models`. Teardown closes connections, then awaits the base hook.
- Test models must not declare an app in `Meta`; models declaring another app never get a table name.
- Assert `db_table` after initialization, not only generator output.
- Cover models without and with an explicit table, using separate classes, since names are fixed per process.
- Outcomes must not depend on test order. Do not use `asyncio.run`.
