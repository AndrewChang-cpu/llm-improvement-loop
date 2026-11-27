## Goals
- Let an application pass one optional callable to `Tortoise.init` that computes the table name of each registered model without an explicit table name.
- Keep the lowercased model class name as the default when no callable is supplied.

## Scope
- In scope: the `Tortoise.init` option, its class-level storage, default name resolution during Tortoise initialization, documentation, changelog entry, example, and tests.
- Out of scope: any per-model `Meta` option for table naming, naming at model class creation, schema, query, or backend changes, and explicit `Meta` table handling.
- Do not implement the pull request's `Meta` attribute; the reference behavior supersedes it.

## Terminology
- Table name generator: optional application callable receiving a model class and returning its table name string.
- Explicit table name: a non-empty `table` value in the model's own `Meta`. It always takes precedence.
- Default table name: the lowercased model class name.
- Initialized model: a model class whose table name an earlier relation-initialization pass in this process already resolved.

## Workflows
1. `Tortoise.init` accepts the generator or none. After configuration is parsed (from config, config file, or db_url) and before apps are registered and relations initialized, it stores the value on the `Tortoise` class. Every call stores its value, so a call without a generator stores none and replaces any earlier value.
2. The existing relation-initialization pass, for each registered model in each app not yet marked initialized:
   - Mark the model initialized.
   - Keep an explicit table name.
   - Otherwise, if a generator is stored, call it with the model class and assign the returned string.
   - Otherwise, assign the lowercased class name, as today.
3. Resolution is one-time per model class per process. Only model class creation clears the initialized marker; later init calls, including the test base class's app-registry reset, do not. Initialized models keep their names, and the generator is not re-invoked for them.
4. Foreign-key, one-to-one, and many-to-many processing in the same pass stays unchanged; its existing guard skips initialized models.

## API contracts
- `Tortoise.init` accepts an optional keyword parameter `table_name_generator`, placed after `routers`, defaulting to none. It takes an optional callable that receives a model class and returns a string.
- `Tortoise` exposes a class attribute with the same name holding the stored callable or none.
- The generator is called with exactly one argument: the model class.
- The model `Meta` option set is unchanged.

## Module architecture
- Storage is a class-level attribute of `Tortoise` in the package's initialization module, alongside `apps` and `_inited`, holding one optional callable that defaults to none. `Tortoise.init` assigns it after config parsing.
- Resolution happens inside the existing per-model loop of relation initialization, in the branch that assigns the lowercased default. That branch is the single decision point for naming. Model classes and the metaclass are not involved.
- No new per-model metadata. Results go into the existing table name field.

## Implementation constraints
- Do not keep a second default-name assignment. Extend the existing branch so the explicit-name check, generator call, and lowercased fallback form one decision.
- Reset the stored generator on every init call, including to none when omitted.
- Do not validate the generator or its return value, and do not wrap its exceptions; they propagate out of `Tortoise.init`.
- Use only generic forms from the standard `typing` module (such as `Type` and `Callable`) in every new or changed Python file, including the example and test module. Builtin lowercase subscripted generics fail at import on Python 3.8, which the project supports.
- Add no packages, lockfile, or project metadata changes.

## Validation
- Every new or changed Python file must pass the repository's ruff lint with the project's pyproject configuration (default rules, E501 ignored). Remove unused imports.
- The example must run without error when executed directly as a script.

## Documentation
- Add a `table_name_generator` entry to the `Tortoise.init` docstring. State that the generator receives the model class, that the default is the lowercased model name when none is given, and give one short prefix-style example. Do not document a per-model `Meta` option.
- Add one bullet to the existing "Added" list under unreleased version 0.21.7, citing "(#1770)" like neighboring entries. Add no heading.
- Add a runnable example under the examples directory that:
  - sets one generator through `Tortoise.init`;
  - defines one model with no explicit table and one with an explicit `table` in `Meta`, with no app value in either `Meta`;
  - registers models using the `__main__` module path, as other examples do. Do not use the file's own module name or a package path; those register no models when run as a script;
  - prints each model's table name and closes connections.

## Behavioral acceptance criteria
- After `Tortoise.init` with a generator, a registered, not-yet-initialized model with no explicit table gets the generator's return value for its class.
- A registered model with an explicit `Meta` table keeps it regardless of the generator.
- After `Tortoise.init` without a generator, such a model gets the lowercased class name.
- A model initialized by an earlier init keeps its name when a later init passes a different generator or none.
- Passing `table_name_generator` as a keyword completes without a TypeError.
- Running the example directly completes without error and prints both table names.

## Test requirements
- Add a test module in the tests directory using the `SimpleTestCase` base from `tortoise.contrib.test`.
- Async setup awaits the base class's async setup hook, then calls `Tortoise.init` with an in-memory database and the generator as a keyword. Register the test module as the model source under the default app label `models`. Async teardown closes connections, then awaits the base class's async teardown hook.
- Test models must not declare an app value in `Meta`. Discovery skips models whose declared app differs from the registered label, and a skipped model never gets a table name.
- Assert `db_table` on model classes after initialization. Do not only call the generator directly, and do not assert the default for a class not registered with an initialized app.
- Cover one model with no explicit table (generated name) and one with an explicit table (precedence).
- Outcomes must not depend on test order. A name is fixed on first initialization per process, so generator-derived and lowercased-default cases must use different model classes. Do not share model classes between test classes or between cases with different generator settings.
- Do not drive the event loop with `asyncio.run` in tests.
