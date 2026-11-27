## Goals
- Let `Tortoise.init` accept an optional table name generator: a callable taking one argument, the model class, and returning a table name string. It names each registered model lacking an explicit table name; default: lowercased class name.

## Scope
- Out of scope: per-model `Meta` options, class-creation naming, schema, queries, backends.

## Workflows
1. `Tortoise.init` stores the generator (or none) after config parsing and before apps and relations initialize. Each call overwrites it, so omitting it clears it.
2. In the existing relation-initialization pass, mark each registered, uninitialized model initialized, then name it. Precedence: explicit `Meta` table name, then stored generator result, then lowercased class name.
3. Only model class creation clears the initialized marker. Later `Tortoise.init` calls, including the test registry reset, neither rename models nor call the generator again.

## API contracts
- `Tortoise.init` accepts optional keyword `table_name_generator` after `routers`, defaulting to none.

## Module architecture
- Store the callable as a `Tortoise` class attribute beside `apps` and `_inited`. Resolve names in the existing per-model default-assignment branch.

## Implementation constraints
- Do not validate the generator or its return value; exceptions propagate.
- Use `Type` and `Callable` from `typing`, not lowercase subscripted builtins, which fail on Python 3.8. Changed files must pass ruff with no unused imports; add no packages or metadata changes.

## Documentation
- Document the option in the `Tortoise.init` docstring with a short example.
- Add a "(#1770)" bullet to the "Added" list under unreleased version 0.21.7.
- Add a runnable `__main__` example: one generator; two models declaring no app, one with an explicit `Meta` table; print each table name; close connections.

## Test requirements
- Add a test module with `SimpleTestCase` from `tortoise.contrib.test`.
- Setup awaits the base hook, then calls `Tortoise.init` with an in-memory database, the generator as a keyword, and this module as model source under app label `models`. Teardown closes connections, then awaits the base hook.
- Test models must declare no app in `Meta`; models declaring another app are never named.
- Assert `db_table` after initialization, not only generator output.
- Use separate classes with and without an explicit table, since names are fixed per process.
- Outcomes must not depend on test order. Do not use `asyncio.run`.
