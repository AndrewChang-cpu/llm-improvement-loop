## Goals
- Let applications pass one optional callable to `Tortoise.init` that names each registered model lacking an explicit table name. Without it, use the lowercased class name.

## Scope
- In scope: the `Tortoise.init` option, stored value, default resolution, documentation, changelog, example, and tests.
- Out of scope: per-model `Meta` table options, class-creation naming, schema, query, and backend changes. Do not implement the pull request's `Meta` attribute.

## Terminology
- Table name generator: the optional callable. It receives a model class and returns a table name string.
- Explicit table name: a non-empty `table` value in the model's own `Meta`. It always wins.

## Workflows
1. `Tortoise.init` stores the generator, or none, after config parsing and before apps are registered and relations are initialized. Each call overwrites the stored value, so omitting the generator clears an earlier one.
2. In the existing relation-initialization pass, each registered model not yet initialized is marked initialized, then named: an explicit table name is kept; otherwise the generator's result is used if stored; otherwise the lowercased class name.
3. Naming happens once per model per process. Only class creation clears the initialized marker, so later `Tortoise.init` calls, including the test registry reset, neither rename models nor re-invoke the generator.
4. Foreign-key, one-to-one, and many-to-many processing is unchanged.

## API contracts
- `Tortoise.init` accepts an optional keyword parameter `table_name_generator` after `routers`, defaulting to none.
- `Tortoise` has a class attribute of the same name holding the stored callable or none.
- The generator receives exactly one argument, the model class.

## Module architecture
- Store the callable beside `apps` and `_inited`. Resolve names in the existing per-model branch that assigns the lowercased default.

## Implementation constraints
- Add no per-model `Meta` option or class-creation naming.
- Do not validate the generator or its return value; exceptions propagate.
- In changed Python files, use generic `typing` forms such as `Type` and `Callable`, since lowercase subscripted builtins fail on Python 3.8. Add no packages or metadata changes.
- Changed Python files must pass the repository's ruff lint.

## Documentation
- Document `table_name_generator` in the `Tortoise.init` docstring: the model-class argument, the lowercased default, and one short example.
- Add a "(#1770)" bullet to the "Added" list under unreleased version 0.21.7.
- Add a runnable example: one generator; one model without and one with an explicit `Meta` table (no app value); registration through the `__main__` module path; print each table name; close connections.

## Test requirements
- Add a test module using `SimpleTestCase` from `tortoise.contrib.test`.
- Async setup awaits the base setup hook, then calls `Tortoise.init` with an in-memory database, the generator as a keyword, and this module as the model source under app label `models`. Async teardown closes connections, then awaits the base teardown hook.
- Test models must not declare an app value in `Meta`; models whose declared app differs from the label never get a table name.
- Assert `db_table` on model classes after initialization, not only the generator's direct output.
- Cover one model without and one with an explicit table, using separate classes for generated and default names, since a name is fixed on first initialization per process.
- A model initialized earlier keeps its name when a later call passes a different generator or none.
- Outcomes must not depend on test order. Do not use `asyncio.run`.
