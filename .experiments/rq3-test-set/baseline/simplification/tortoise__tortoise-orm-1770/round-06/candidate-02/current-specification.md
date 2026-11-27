## Goals
- Let an application pass one optional callable to `Tortoise.init` that computes the table name of each registered model lacking an explicit table name. Without it, keep the lowercased class name.

## Scope
- In scope: the `Tortoise.init` option, stored value, default resolution, documentation, changelog, example, and tests.
- Out of scope: per-model `Meta` table options, class-creation naming, schema, query, and backend changes. Do not implement the pull request's `Meta` attribute.

## Terminology
- Table name generator: the optional callable. It receives a model class and returns a table name string.
- Explicit table name: a non-empty `table` value in the model's own `Meta`. It always takes precedence.
- Initialized model: a model whose table name was already resolved in this process.

## Workflows
1. `Tortoise.init` stores the generator, or none, after config parsing and before apps are registered and relations are initialized. Each call overwrites the stored value, so omitting the generator clears an earlier one.
2. In the existing relation-initialization pass, for each registered model not yet initialized, mark it initialized, then resolve its name:
   - Keep an explicit table name.
   - Otherwise, if a generator is stored, assign its return value for the model class.
   - Otherwise, assign the lowercased class name.
3. Resolution happens once per model class per process. Only model class creation clears the initialized marker, so later `Tortoise.init` calls, including the test base class's registry reset, neither re-resolve names nor re-invoke the generator.
4. Foreign-key, one-to-one, and many-to-many processing in the same pass is unchanged.

## API contracts
- `Tortoise.init` accepts an optional keyword parameter `table_name_generator`, placed after `routers`, defaulting to none.
- `Tortoise` exposes a class attribute of the same name holding the stored callable or none.
- The generator receives exactly one argument, the model class.

## Module architecture
- Store the callable as a class attribute of `Tortoise` in the package initialization module, beside `apps` and `_inited`.
- Resolve names in the existing per-model branch that assigns the lowercased default.

## Implementation constraints
- Add no per-model `Meta` option, metaclass naming path, or class-creation naming.
- Do not validate the generator or its return value; exceptions propagate.
- Use generic `typing` forms such as `Type` and `Callable` in new or changed Python files, since lowercase subscripted builtins fail on Python 3.8. Add no packages or project metadata changes.
- New or changed Python files must pass the repository's ruff lint. Remove unused imports.

## Documentation
- Add a `table_name_generator` entry to the `Tortoise.init` docstring: it receives the model class, the default is the lowercased model name, plus one short example.
- Add one "(#1770)" bullet to the existing "Added" list under unreleased version 0.21.7.
- Add a runnable example under the examples directory that:
  - sets one generator through `Tortoise.init`;
  - defines one model without an explicit table and one with an explicit `table` in `Meta`, neither declaring an app value;
  - registers models via the `__main__` module path, as other examples do;
  - prints each table name, closes connections, and runs without error.

## Behavioral acceptance criteria
- With a generator, a registered, not-yet-initialized model without an explicit table gets the generator's return value; an explicit `Meta` table is kept.
- Without a generator, such a model gets the lowercased class name.
- A model initialized by an earlier call keeps its name when a later call passes a different generator or none.

## Test requirements
- Add a test module in the tests directory using `SimpleTestCase` from `tortoise.contrib.test`.
- Async setup awaits the base setup hook, then calls `Tortoise.init` with an in-memory database, the generator as a keyword, and this module as the model source under app label `models`. Async teardown closes connections, then awaits the base teardown hook.
- Test models must not declare an app value in `Meta`; models whose declared app differs from the label never get a table name.
- Assert `db_table` on model classes after initialization, not only the generator's direct output.
- Cover one model without an explicit table and one with an explicit table, using separate model classes for generator-derived and default-name cases, since a name is fixed on first initialization per process.
- Outcomes must not depend on test order. Do not use `asyncio.run` in tests.
