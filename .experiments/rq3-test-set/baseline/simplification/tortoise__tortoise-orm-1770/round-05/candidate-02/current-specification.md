## Goals
- Let an application pass one optional callable to `Tortoise.init` that computes the table name of each registered model lacking an explicit table name. Without it, keep the lowercased class name as the default.

## Scope
- In scope: the `Tortoise.init` option, its stored value, default resolution, documentation, changelog, example, and tests.
- Out of scope: per-model `Meta` table options, naming at class creation, schema, query, or backend changes. Do not implement the pull request's `Meta` attribute.

## Terminology
- Table name generator: the optional callable. It receives a model class and returns a table name string.
- Explicit table name: a non-empty `table` value in the model's own `Meta`. It always takes precedence.
- Initialized model: a model whose table name was already resolved in this process.

## Workflows
1. `Tortoise.init` stores the generator, or none, on the `Tortoise` class after config parsing and before apps are registered and relations are initialized. Each call overwrites the stored value, so a call without a generator clears an earlier one.
2. In the existing relation-initialization pass, for each registered model not yet initialized:
   - Mark it initialized.
   - Keep an explicit table name.
   - Otherwise, if a generator is stored, call it with the model class and assign its return value.
   - Otherwise, assign the lowercased class name.
3. Resolution happens once per model class per process. Only model class creation clears the initialized marker, so later `Tortoise.init` calls, including the test base class's app-registry reset, neither re-resolve names nor re-invoke the generator.
4. Foreign-key, one-to-one, and many-to-many processing in the same pass is unchanged; its existing guard skips initialized models.

## API contracts
- `Tortoise.init` accepts an optional keyword parameter `table_name_generator`, placed after `routers`, defaulting to none.
- `Tortoise` exposes a class attribute of the same name holding the stored callable or none.
- The generator receives exactly one argument, the model class. The `Meta` option set is unchanged.

## Module architecture
- Store the callable as a class attribute of `Tortoise` in the package initialization module, beside `apps` and `_inited`, assigned in `Tortoise.init` after config parsing.
- Resolve names in the existing per-model branch that assigns the lowercased default, the single naming decision point.

## Implementation constraints
- Add no per-model `Meta` option, metaclass naming path, or naming at class creation.
- Do not validate the generator or its return value; exceptions propagate out of `Tortoise.init`.
- Use generic `typing` forms such as `Type` and `Callable` in every new or changed Python file, since lowercase subscripted builtins fail on Python 3.8. Add no packages or project metadata changes.
- Every new or changed Python file must pass the repository's ruff lint with its pyproject configuration. Remove unused imports.

## Documentation
- Add a `table_name_generator` entry to the `Tortoise.init` docstring: the generator receives the model class, the default is the lowercased model name, and one short prefix-style example. Do not document a `Meta` option.
- Add one bullet citing "(#1770)" to the existing "Added" list under unreleased version 0.21.7, matching surrounding entries. Add no heading.
- Add a runnable example under the examples directory that:
  - sets one generator through `Tortoise.init`;
  - defines one model without an explicit table and one with an explicit `table` in `Meta`, neither declaring an app value;
  - registers models via the `__main__` module path, as other examples do, since package paths fail when run as a script;
  - prints each table name, closes connections, and runs without error when executed directly.

## Behavioral acceptance criteria
- After `Tortoise.init` with a generator, a registered, not-yet-initialized model without an explicit table gets the generator's return value.
- A registered model with an explicit `Meta` table keeps it regardless of the generator.
- After `Tortoise.init` without a generator, such a model gets the lowercased class name.
- A model initialized by an earlier init keeps its name when a later call passes a different generator or none.
- Passing `table_name_generator` as a keyword raises no TypeError.

## Test requirements
- Add a test module in the tests directory using `SimpleTestCase` from `tortoise.contrib.test`.
- Async setup awaits the base setup hook, then calls `Tortoise.init` with an in-memory database, the generator as a keyword, and this module as the model source under app label `models`. Async teardown closes connections, then awaits the base teardown hook.
- Test models must not declare an app value in `Meta`; models whose declared app differs from the label are skipped and never get a table name.
- Assert `db_table` on model classes after initialization, not only the generator's direct output.
- Cover one model without an explicit table and one with an explicit table.
- Outcomes must not depend on test order. Generator-derived and default-name cases must use different model classes, since a name is fixed on first initialization per process.
- Do not use `asyncio.run` in tests.
