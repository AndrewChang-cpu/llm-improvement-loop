## Goals
- Let an application pass one optional callable to `Tortoise.init` that names registered models lacking an explicit table; otherwise use the lowercased class name.

## Scope
- In scope: the `Tortoise.init` option, stored value, default resolution, documentation, changelog, example, and tests.
- Out of scope: per-model `Meta` table options, class-creation naming, schema, query, backend changes, and the pull request's `Meta` attribute.

## Terminology
- Table name generator: the optional callable. It receives a model class and returns a table name string.
- Explicit table name: a non-empty `table` value in the model's own `Meta`. It always wins.

## Workflows
1. `Tortoise.init` stores the generator, or none, before relations are initialized. Each call overwrites the stored value, so omitting the generator clears it.
2. In the existing relation-initialization pass, each uninitialized registered model is marked initialized, then named: explicit table kept; else the generator's return value if stored; else the lowercased class name.
3. Each model is named once per process. Only model class creation clears the initialized marker, so later `Tortoise.init` calls, including test registry resets, never rename models or re-invoke the generator.
4. Relation processing for foreign keys, one-to-one, and many-to-many is unchanged.

## API contracts
- `Tortoise.init` accepts an optional keyword parameter `table_name_generator` after `routers`, defaulting to none.
- `Tortoise` has a class attribute of the same name holding the stored callable or none.
- The generator receives exactly one argument, the model class.

## Module architecture
- Store the callable as a `Tortoise` class attribute beside `apps` and `_inited`. Resolve names in the existing per-model branch that assigns the lowercased default.

## Implementation constraints
- Add no per-model `Meta` option or class-creation naming path.
- Do not validate the generator or its return value; exceptions propagate.
- Use generic `typing` forms such as `Type` and `Callable` in changed Python files, since lowercase subscripted builtins fail on Python 3.8. Add no packages or metadata changes.
- Changed Python files must pass the repository's ruff lint.

## Documentation
- Add a `table_name_generator` entry to the `Tortoise.init` docstring with the model-class argument, lowercased default, and one short example.
- Add a "(#1770)" bullet to the "Added" list under unreleased version 0.21.7.
- Add a runnable example: one generator; models without and with an explicit `Meta` table, neither declaring an app; register via `__main__`; print each table name; close connections.

## Behavioral acceptance criteria
- With a generator, uninitialized registered models without explicit tables get its return value; explicit tables are kept.
- Without a generator, such a model gets the lowercased class name.
- A model initialized earlier keeps its name when a later call passes a different generator or none.

## Test requirements
- Add a test module using `SimpleTestCase` from `tortoise.contrib.test`.
- Async setup awaits the base hook, then calls `Tortoise.init` with an in-memory database, the generator as a keyword, and this module as source under app label `models`. Async teardown closes connections, then awaits the base teardown hook.
- Test models must not declare an app value in `Meta`; models declaring a different app never get a table name.
- Assert `db_table` after initialization, not only the generator's output.
- Cover one model without and one with an explicit table, using separate classes for generated and default names, since a name is fixed per process.
- Outcomes must not depend on test order. Do not use `asyncio.run`.
