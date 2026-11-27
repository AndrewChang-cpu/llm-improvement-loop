## Goals
- Let an application pass one optional callable to `Tortoise.init` that computes the table name of each registered model without an explicit table name.
- Keep the lowercased model class name as the default when no callable is supplied.

## Scope
- In scope: the `Tortoise.init` option, its stored class-level value, default resolution, documentation, changelog entry, example, and tests.
- Out of scope: per-model `Meta` options for table naming, naming at class creation, and schema, query, or backend changes. The pull request text describing a `Meta` attribute is superseded and must not be implemented.

## Terminology
- Table name generator: the optional application callable. It receives a model class and returns the table name as a string.
- Explicit table name: a non-empty `table` value in the model's own `Meta`. It always takes precedence.
- Initialized model: a model whose table name was already resolved by an earlier relation-initialization pass in the same process.

## Workflows
1. `Tortoise.init` stores the generator, or none, on the `Tortoise` class after configuration is parsed and before apps are registered and relations are initialized. Every call overwrites the stored value.
2. In the existing relation-initialization pass, for each registered model not yet initialized: mark it initialized, then name it. An explicit table name is kept. Otherwise, if a generator is stored, its returned string is assigned. Otherwise the lowercased class name is assigned, as today.
3. Resolution happens once per model class per process. Only model class creation clears the initialized marker, so a later `Tortoise.init`, including the test base class's app-registry reset, does not re-resolve an initialized model.
4. Foreign-key, one-to-one, and many-to-many processing in the same pass stays unchanged.

## API contracts
- `Tortoise.init` accepts an optional keyword parameter named `table_name_generator`, placed after `routers`, defaulting to none.
- `Tortoise` exposes a class attribute with the same name, holding the stored callable or none.
- The generator is called with exactly one argument, the model class. The model `Meta` option set is unchanged.

## Module architecture
- Storage is a class-level attribute of `Tortoise` in the package initialization module, alongside `apps` and `_inited`, assigned in `Tortoise.init` after config parsing.
- Naming happens in the existing per-model loop of relation initialization, in the branch that assigns the lowercased default. That branch is the single naming decision point. Model classes and the metaclass take no part.

## Implementation constraints
- Do not add a per-model `Meta` option, a metaclass naming path, or name computation at class creation.
- Keep one decision in the existing branch: explicit-name check, generator call, and lowercased fallback. Do not keep a second default-name assignment.
- Do not reset initialized markers or re-derive names for initialized models.
- Do not validate the generator or its return value, and do not wrap its exceptions. They propagate out of `Tortoise.init`.
- Every new or changed Python file, including the example and test module, uses generic forms from the standard `typing` module, such as `Type` and `Callable`. Builtin lowercase subscripted generics fail at import on Python 3.8, which the project supports. Add no packages or project metadata changes.

## Validation
- Every new or changed Python file must pass the repository's ruff lint with the project's pyproject configuration (E501 ignored). Remove unused imports.
- The example must run without error when executed directly as a script.

## Documentation
- Add a `table_name_generator` entry to the `Tortoise.init` docstring. State that the generator receives the model class, that the default is the lowercased model name, and give one short prefix-style example. Do not document a `Meta` option.
- Add one bullet to the existing "Added" list under unreleased version 0.21.7, citing "(#1770)" like the surrounding entries. Add no heading.
- Add a runnable example under the examples directory that sets one generator, defines one model without an explicit table and one with an explicit `table` in `Meta` (no app value in either), registers models using the `__main__` module path, and prints each table name. Package paths such as `examples.<name>` fail or register no models when run as a script. Close connections afterward.

## Behavioral acceptance criteria
- With a generator, a registered, not-yet-initialized model without an explicit table gets the generator's return value for its class. An explicit `Meta` table is kept regardless of the generator.
- Without a generator, such a model gets the lowercased class name.
- A model initialized by an earlier init keeps its name when a later `Tortoise.init` passes a different generator or none.
- Passing `table_name_generator` as a keyword raises no TypeError.
- Every model class in the test module receives a name during setup. No test model is skipped by discovery.

## Test requirements
- Add a test module in the tests directory using the `SimpleTestCase` base from `tortoise.contrib.test`.
- Async setup awaits the base setup hook, then calls `Tortoise.init` with an in-memory database, the generator as a keyword, and the test module as the model source under the default app label `models`. Async teardown closes connections, then awaits the base teardown hook.
- Test models must not declare an app value in `Meta`. Discovery skips models whose declared app differs from the registered label.
- Assert `db_table` on model classes after initialization. Do not only call the generator directly.
- Cover one model without an explicit table and one with an explicit table (precedence).
- A name is fixed on first initialization per process. Generator-derived and lowercased-default cases must use different model classes, and no model class may be shared between test classes or between cases with different generator settings, so outcomes do not depend on test order.
- Do not drive the event loop with `asyncio.run` in tests.
