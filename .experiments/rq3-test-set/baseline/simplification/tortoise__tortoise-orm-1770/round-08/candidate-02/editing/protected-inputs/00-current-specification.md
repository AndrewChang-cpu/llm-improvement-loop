## Goals
- Let an application pass one optional callable to `Tortoise.init` that names the table of each registered model lacking an explicit table name. Without it, use the lowercased class name.

## Scope
- In scope: the `Tortoise.init` option, default resolution, documentation, changelog, example, and tests.
- Out of scope: per-model `Meta` table options, class-creation naming, schema, query, and backend changes, including the pull request's `Meta` attribute.

## Terminology
- Table name generator: the optional callable. It receives a model class and returns a table name string.
- Explicit table name: a non-empty `table` value in the model's own `Meta`. It always wins.

## Workflows
1. `Tortoise.init` stores the generator, or none, after config parsing and before apps are registered and relations are initialized. Each call overwrites the stored value, so omitting the generator clears it.
2. In the existing relation-initialization pass, each registered, uninitialized model is marked initialized, then named: explicit table name, else generator result if stored, else lowercased class name.
3. Each model is named once per process. Only model class creation clears the initialized marker, so later `Tortoise.init` calls, including the test registry reset, neither rename models nor re-invoke the generator. A model initialized earlier keeps its name.
4. Foreign-key, one-to-one, and many-to-many processing is unchanged.

## API contracts
- `Tortoise.init` accepts an optional keyword `table_name_generator` after `routers`, defaulting to none.
- `Tortoise` has a class attribute of the same name holding the stored callable or none.
- The generator receives exactly one argument, the model class.

## Module architecture
- Store the callable as a `Tortoise` class attribute beside `apps` and `_inited`. Resolve names in the existing per-model branch that assigns the lowercased default.

## Implementation constraints
- Add no per-model `Meta` option, metaclass naming path, or class-creation naming.
- Do not validate the generator or its return value; exceptions propagate.
- Use generic `typing` forms such as `Type` and `Callable` in changed Python files, since lowercase subscripted builtins fail on Python 3.8. Add no packages or metadata changes.
- Changed Python files must pass ruff lint, with no unused imports.

## Documentation
- Document the option in the `Tortoise.init` docstring: model-class argument, lowercased default, one short example.
- Add a "(#1770)" bullet to the "Added" list under unreleased version 0.21.7.
- Add a runnable example: one generator, one model without and one with an explicit `Meta` table (neither declaring an app value), registered via the `__main__` module path, printing each table name, then closing connections.

## Test requirements
- Add a test module using `SimpleTestCase` from `tortoise.contrib.test`.
- Async setup awaits the base setup hook, then calls `Tortoise.init` with an in-memory database, the generator as a keyword, and this module as model source under app label `models`. Async teardown closes connections, then awaits the base teardown hook.
- Test models must not declare an app value in `Meta`; models declaring a different app never get a table name.
- Assert `db_table` after initialization, not only the generator's direct output.
- Cover a model without and one with an explicit table, using separate classes for generated and default names, since names are fixed per process.
- Outcomes must not depend on test order. Do not use `asyncio.run`.
