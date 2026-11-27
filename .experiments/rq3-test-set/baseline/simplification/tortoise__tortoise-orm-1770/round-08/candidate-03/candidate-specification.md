## Goals
- Let `Tortoise.init` accept one optional callable that names each registered model lacking an explicit table. Without it, use the lowercased class name.

## Scope
- Out of scope: per-model `Meta` table options, metaclass or class-creation naming, schema, query, and backend changes, including the pull request's `Meta` attribute.

## Terminology
- Table name generator: the optional callable taking a model class and returning a table name string.
- Explicit table name: a non-empty `table` in the model's own `Meta`; it always wins.

## Workflows
1. `Tortoise.init` stores the generator, or none, after config parsing and before apps and relations are initialized. Each call overwrites the stored value, so omitting the generator clears it.
2. In the existing relation-initialization pass, mark each registered, uninitialized model initialized, then name it: explicit table, stored generator result, or lowercased class name.
3. Each model is named once per process. Only model class creation clears the initialized marker, so later `Tortoise.init` calls, including the test registry reset, neither rename models nor re-invoke the generator.

## API contracts
- `Tortoise.init` accepts an optional keyword `table_name_generator` after `routers`, defaulting to none.
- `Tortoise` has a same-named class attribute holding the stored callable or none.
- The generator receives exactly one argument, the model class.

## Module architecture
- Store the callable as a `Tortoise` class attribute beside `apps` and `_inited`. Resolve names in the existing per-model branch that assigns the lowercased default. Leave foreign-key, one-to-one, and many-to-many processing unchanged.

## Implementation constraints
- Do not validate the generator or its return value; exceptions propagate.
- Use generic `typing` forms such as `Type` and `Callable` in changed Python files; lowercase subscripted builtins fail on Python 3.8. Add no packages or metadata changes.
- Changed Python files must pass ruff lint, with no unused imports.

## Documentation
- Document the option in the `Tortoise.init` docstring: model-class argument, lowercased default, one short example.
- Add a "(#1770)" bullet to the "Added" list under unreleased version 0.21.7.
- Add a runnable example: one generator and two models, one with and one without an explicit `Meta` table (neither declaring an app value), registered via `__main__`, printing each table name, then closing connections.

## Test requirements
- Add a test module using `SimpleTestCase` from `tortoise.contrib.test`.
- Setup awaits the base setup hook, then calls `Tortoise.init` with an in-memory database, the generator as a keyword, and this module as model source under app label `models`. Teardown closes connections, then awaits the base teardown hook.
- Test models must not declare an app in `Meta`; other apps' models get no table name.
- Assert `db_table` after initialization, not just the generator's output.
- Cover models with and without an explicit table, using separate classes for each, since names are fixed per process.
- Outcomes must not depend on test order. Do not use `asyncio.run`.
