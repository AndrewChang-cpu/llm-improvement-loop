## Goals
- Let `Tortoise.init` accept an optional callable that names each registered model lacking an explicit table name. Default: the lowercased class name.

## Scope
- In scope: the option, default resolution, documentation, changelog, example, and tests.
- Out of scope: per-model `Meta` options, class-creation naming, schema, query, and backend changes.

## Terminology
- Table name generator: the optional callable. It receives a model class and returns a table name string.

## Workflows
1. `Tortoise.init` stores the generator, or none, after config parsing and before apps and relations are initialized. Each call overwrites it, so omitting the generator clears it.
2. In the existing relation-initialization pass, mark each registered, uninitialized model initialized, then name it. Explicit `Meta` table name always wins; otherwise use the generator result if stored, else the lowercased class name.
3. Only model class creation clears the initialized marker, so later `Tortoise.init` calls, including the test registry reset, neither rename models nor re-invoke the generator.
4. Foreign-key, one-to-one, and many-to-many processing is unchanged.

## API contracts
- `Tortoise.init` accepts an optional keyword `table_name_generator` after `routers`, defaulting to none.
- The generator receives exactly one argument, the model class.

## Module architecture
- Store the callable as a `Tortoise` class attribute of the same name, beside `apps` and `_inited`. Resolve names in the existing per-model default-assignment branch.

## Implementation constraints
- Add no per-model `Meta` option or class-creation naming path.
- Do not validate the generator or its return value; exceptions propagate.
- Use generic `typing` forms such as `Type` and `Callable` in changed Python files, since lowercase subscripted builtins fail on Python 3.8. Changed files must pass ruff with no unused imports. Add no packages or metadata changes.

## Documentation
- Document the option in the `Tortoise.init` docstring: model-class argument, lowercased default, one short example.
- Add a "(#1770)" bullet to the "Added" list under unreleased version 0.21.7.
- Add a runnable `__main__` example: one generator, two models (one without, one with an explicit `Meta` table, neither declaring an app value), printing each table name, then closing connections.

## Test requirements
- Add a test module using `SimpleTestCase` from `tortoise.contrib.test`.
- Async setup awaits the base hook, then calls `Tortoise.init` with an in-memory database, the generator as a keyword, and this module as model source under app label `models`. Async teardown closes connections, then awaits the base hook.
- Test models must not declare an app value in `Meta`; models declaring another app never get a table name.
- Assert `db_table` after initialization, not just the generator's output.
- Cover models without and with an explicit table, using separate classes, since names are fixed per process.
- Outcomes must not depend on test order. Do not use `asyncio.run`.
