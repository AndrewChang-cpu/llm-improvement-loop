## Goals
- Let an application pass one optional callable to `Tortoise.init` that computes the table name of each registered model lacking an explicit table name.
- Otherwise keep the lowercased class name.

## Scope
- In scope: the `Tortoise.init` option, its stored value, default resolution, documentation, changelog, example, tests.
- Out of scope: per-model `Meta` table options, naming at class creation, schema, query, or backend changes. Do not implement the pull request's `Meta` attribute; the reference behavior supersedes it.

## Terminology
- Table name generator: the optional callable. It receives a model class and returns a table name string.
- Explicit table name: a non-empty `table` value in the model's own `Meta`. It always takes precedence.
- Initialized model: a model whose table name was already resolved in this process.

## Workflows
1. `Tortoise.init` stores the generator, or none, on the `Tortoise` class after config parsing and before apps are registered and relations initialized. Each call overwrites the stored value.
2. In the existing relation-initialization pass, for each registered model not yet initialized:
   - Mark it initialized.
   - Keep an explicit table name.
   - Otherwise, if a generator is stored, call it with the model class and assign the returned string.
   - Otherwise, assign the lowercased class name, as today.
3. Names resolve once per model class per process. Only model class creation clears the initialized marker, so later `Tortoise.init` calls, including the test base class's registry reset, neither re-resolve names nor re-invoke the generator.
4. Foreign-key, one-to-one, and many-to-many processing is unchanged; its existing guard skips initialized models.

## API contracts
- `Tortoise.init` accepts optional keyword `table_name_generator` after `routers`, default none. The value is an optional callable taking a model class and returning a string.
- `Tortoise` exposes a class attribute of the same name holding the stored callable or none.
- The generator receives exactly one argument, the model class. The `Meta` option set is unchanged.

## Module architecture
- Storage is a class attribute of `Tortoise` in the package initialization module, beside `apps` and `_inited`, assigned in `Tortoise.init` after config parsing.
- Resolution happens in the existing per-model loop, in the branch assigning the lowercased default.

## Implementation constraints
- Do not add a per-model `Meta` option, a metaclass naming path, or naming at class creation.
- Do not validate the generator or its return value, and do not wrap its exceptions; they propagate out of `Tortoise.init`.
- Every new or changed Python file uses generic `typing` forms such as `Type` and `Callable`, because builtin lowercase generics fail at import on Python 3.8. Add no packages or project metadata changes.
- Every new or changed Python file must pass the repository's ruff lint using the pyproject configuration (E501 ignored). Remove unused imports.

## Documentation
- Add a `table_name_generator` entry to the `Tortoise.init` docstring: the generator receives the model class, the default is the lowercased model name, and one short prefix-style example. Do not document a `Meta` option.
- Add one bullet citing "(#1770)" to the existing "Added" list under unreleased version 0.21.7. Add no heading.
- Add a runnable example under the examples directory that:
  - sets one generator through `Tortoise.init`;
  - defines one model without an explicit table and one with an explicit `table`, neither declaring an app value;
  - registers models using the `__main__` module path, since package paths fail or register no models when run as a script;
  - prints each table name, closes connections, and runs without error.

## Behavioral acceptance criteria
- With a generator, a registered, not-yet-initialized model without an explicit table gets the generator's return value for its class; an explicit `Meta` table always wins.
- Without a generator, such a model gets the lowercased class name.
- A model initialized by an earlier init keeps its name when a later init passes a different generator or none.
- Passing `table_name_generator` as a keyword raises no TypeError.

## Test requirements
- Add a test module in the tests directory using the `SimpleTestCase` base from `tortoise.contrib.test`.
- Async setup awaits the base setup hook, then calls `Tortoise.init` with an in-memory database, the generator as a keyword, and the test module as model source under the default app label `models`. Async teardown closes connections, then awaits the base teardown hook.
- Test models must not declare an app value in `Meta`; models whose declared app differs from the registered label are skipped and never get a table name.
- Assert `db_table` on model classes after initialization.
- Cover one model without an explicit table and one with an explicit table.
- Outcomes must not depend on test order. Generator-derived and lowercased-default cases must use different model classes, since a name is fixed on first initialization per process.
- Do not drive the event loop with `asyncio.run`.
