## Goals
- Let `Tortoise.init` accept one optional callable that names each registered model lacking an explicit table. Without it, keep the lowercased class name.

## Scope
- Out of scope: `Meta` table options, class-creation naming, schema, query, and backend changes. Changes cover the `Tortoise.init` option, stored value, default resolution, documentation, changelog, example, and tests.

## Terminology
- Table name generator: the optional callable; receives a model class and returns a table name string.
- Explicit table name: a non-empty `table` value in the model's own `Meta`. It always takes precedence.

## Workflows
1. `Tortoise.init` stores the generator, or none, after config parsing and before apps and relations are initialized. Each call overwrites the stored value, including with none.
2. In the existing relation-initialization pass, for each registered model not yet initialized, mark it initialized, then resolve its name: keep an explicit table name; otherwise use the generator's return value if stored; otherwise use the lowercased class name.
3. Each model resolves once per process. Only model class creation clears the initialized marker, so later `Tortoise.init` calls, including the test base class's registry reset, neither re-resolve names nor re-invoke the generator.
4. Foreign-key, one-to-one, and many-to-many processing in that pass is unchanged.

## API contracts
- `Tortoise.init` accepts an optional keyword parameter `table_name_generator` after `routers`, defaulting to none.
- `Tortoise` exposes a class attribute of the same name holding the stored callable or none.
- The generator receives exactly one argument, the model class.

## Module architecture
- Store the callable as a class attribute of `Tortoise` in the package initialization module, beside `apps` and `_inited`.
- Resolve names in the existing per-model default branch.

## Implementation constraints
- Do not validate the generator or its return value; exceptions propagate.
- Use generic `typing` forms such as `Type` and `Callable` in changed Python files; lowercase subscripted builtins fail on Python 3.8. Add no packages or metadata changes.
- Changed Python files must pass the repository's ruff lint; remove unused imports.

## Documentation
- Add a `table_name_generator` entry to the `Tortoise.init` docstring: receives the model class, default is the lowercased model name, with one short example.
- Add one "(#1770)" bullet to the existing "Added" list under unreleased version 0.21.7.
- Add a runnable example under the examples directory that:
  - sets one generator through `Tortoise.init`;
  - defines one model without an explicit table and one with an explicit `Meta` table, neither declaring an app;
  - registers models via the `__main__` module path, as other examples do;
  - prints each table name, closes connections, and runs without error.

## Behavioral acceptance criteria
- With a generator, a registered, not-yet-initialized model without an explicit table gets the generator's return value; an explicit `Meta` table is kept.
- Without a generator, such a model gets the lowercased class name.
- A model initialized by an earlier call keeps its name after a later call with a different generator or none.

## Test requirements
- Add a test module in the tests directory using `SimpleTestCase` from `tortoise.contrib.test`.
- Async setup awaits the base setup hook, then calls `Tortoise.init` with an in-memory database, the generator as a keyword, and this module as the model source under app label `models`. Async teardown closes connections, then awaits the base teardown hook.
- Test models must not declare an app in `Meta`; models whose declared app differs from the label never get a table name.
- Assert `db_table` on model classes after initialization, not only the generator's direct output.
- Cover one model without and one with an explicit table, using separate model classes for generator-derived and default-name cases, since a name is fixed on first initialization per process.
- Outcomes must not depend on test order. Do not use `asyncio.run` in tests.
