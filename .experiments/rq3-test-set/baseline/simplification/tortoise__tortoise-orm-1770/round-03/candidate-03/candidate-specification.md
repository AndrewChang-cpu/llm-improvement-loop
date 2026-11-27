## Goals
- Let an application pass one optional callable to `Tortoise.init` that computes the table name of each registered model without an explicit table name.
- Without a callable, keep the lowercased model class name as the default.

## Scope
- In scope: the `Tortoise.init` option, its stored class-level value, default resolution, documentation, changelog entry, example, and tests.
- Out of scope: per-model `Meta` table naming, naming at class creation, schema, query, and backend changes.
- Do not implement the `Meta` attribute described in the pull request text; the reference behavior supersedes it.

## Terminology
- Table name generator: the optional callable. It receives a model class and returns the table name as a string.
- Explicit table name: a non-empty `table` value in the model's own `Meta`. It always takes precedence.
- Initialized model: a model whose table name was resolved by an earlier relation-initialization pass in the same process.

## Workflows
1. `Tortoise.init` stores the generator, or none, on the `Tortoise` class after parsing configuration and before apps are registered and relations are initialized. Every call overwrites the stored value.
2. In the existing relation-initialization loop, for each registered model not yet initialized:
   - Mark it initialized.
   - Keep an explicit table name.
   - Otherwise, if a generator is stored, call it with the model class and assign its returned string.
   - Otherwise, assign the lowercased class name.
3. Resolution happens once per model class per process. Only model class creation clears the initialized marker, so a later `Tortoise.init`, including the test base class's app-registry reset, does not. An initialized model keeps its name and the generator is not re-invoked.
4. Foreign-key, one-to-one, and many-to-many processing in the same pass is unchanged; its existing guard skips initialized models.

## API contracts
- `Tortoise.init` accepts an optional keyword parameter `table_name_generator`, placed after `routers`, defaulting to none.
- `Tortoise` exposes a class attribute of the same name holding the stored callable or none.
- The generator is called with exactly one argument, the model class. The model `Meta` option set is unchanged.

## Module architecture
- Storage is a class-level attribute of `Tortoise` in the package initialization module, alongside `apps` and `_inited`, assigned in `Tortoise.init` after config parsing.
- Naming happens only in the existing relation-initialization branch that assigns the lowercased default. Model classes and the metaclass take no part.

## Implementation constraints
- Do not add a per-model `Meta` option, a metaclass naming path, or naming at class creation.
- Keep one default-name decision: explicit-name check, generator call, and lowercased fallback live in that branch, with no second default assignment.
- Do not reset initialized markers or re-derive names for initialized models.
- Do not validate the generator or its return value, and do not wrap its exceptions; they propagate out of `Tortoise.init`.
- New or changed Python files, including the example and tests, use `typing` generics such as `Type` and `Callable`, because lowercase builtin subscripts fail on Python 3.8. Add no packages or project metadata changes.

## Validation
- New or changed Python files must pass the repository's ruff lint with the project's pyproject configuration. Remove unused imports.
- The example must run without error when executed directly as a script.

## Documentation
- Add a `table_name_generator` entry to the `Tortoise.init` docstring: the generator receives the model class, the default is the lowercased model name, and one short prefix-style example. Do not document a `Meta` option.
- Add one bullet citing "(#1770)" to the existing "Added" list under unreleased version 0.21.7. Add no heading.
- Add a runnable example under the examples directory that:
  - sets one generator through `Tortoise.init`;
  - defines one model without an explicit table and one with an explicit `Meta` table, with no app value in either;
  - registers models through the `__main__` module path, as other examples do; package paths such as `examples.<name>` register no models when run as a script;
  - prints each model's table name and closes connections.

## Behavioral acceptance criteria
- After `Tortoise.init` with a generator, a registered, not-yet-initialized model without an explicit table gets the generator's return value.
- A model with an explicit `Meta` table keeps it regardless of the generator.
- After `Tortoise.init` without a generator, such a model gets the lowercased class name.
- A model initialized earlier keeps its name when a later `Tortoise.init` passes a different generator or none.
- Passing `table_name_generator` as a keyword raises no TypeError.

## Test requirements
- Add a test module in the tests directory using the `SimpleTestCase` base from `tortoise.contrib.test`.
- Async setup awaits the base setup hook, then calls `Tortoise.init` with an in-memory database, the generator as a keyword, and the test module as the model source under the default app label `models`. Async teardown closes connections, then awaits the base teardown hook.
- Test models must not declare an app value in `Meta`; discovery skips models whose declared app differs from the registered label, and a skipped model never gets a table name.
- Assert `db_table` on model classes after initialization, not only the generator's direct output.
- Cover one model without an explicit table and one with an explicit table.
- Names are fixed on first initialization per process, so the generator-derived case and the lowercased-default case must use different model classes. Do not share model classes between test classes or between cases with different generator settings.
- Do not drive the event loop with `asyncio.run` in tests.
