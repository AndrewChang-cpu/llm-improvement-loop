CLI argument typing check and parser setup split in lm_eval/__main__.py

## API contracts
- `check_argument_types(parser)`: public module-level function taking an argparse parser; returns nothing. Iterate actions in order, skipping the `help` action and flags whose const is truthy (store_true). Store_false actions are not skipped. For any other action with no type, raise ValueError with message `Argument '<dest>' doesn't have a type specified.` for the first such action. Otherwise return silently.
- `setup_parser()`: returns the full CLI parser with the same arguments, flags, defaults, choices, metavars, and help text as the base parse_eval_args parser, plus the type declarations below. Does not parse.
- Type declarations (argparse type only): `--model`/`-m`, `--tasks`/`-t`, `--model_args`/`-a`, `--wandb_args` are str; `--gen_kwargs` is dict. Keep dict: a non-empty value such as `temperature=0` fails with argparse's invalid-dict error; an empty string yields an empty dict. Do not change it to str or add string parsing. All other arguments are unchanged.
- `parse_eval_args(parser)` -> Namespace: takes the parser from setup_parser, calls check_argument_types first, then returns parser.parse_args.
- `cli_evaluate(args=None)`: when args is falsy, sets parser to setup_parser(), then args to parse_eval_args(parser). No other change; no value validation, isinstance checks, or TypeError.

## Implementation constraints
- Typing is enforced only through each argparse action's type attribute, read by check_argument_types. Do not add a separate expected-type table, a Namespace-level validator, or a helper replacing check_argument_types.
- Untyped arguments raise ValueError; no TypeError in this change.
- Existing type declarations (int, float, str.upper, partial seed, etc.) are unchanged.
- Add no imports or dependencies.
- Format with ruff format (line length 88); lint with ruff isort rules. Long help string literals stay as they are.

## Module architecture
- lm_eval/__main__.py, in order: parse_value (unchanged), check_argument_types, setup_parser, parse_eval_args, cli_evaluate. setup_parser takes over the parser-construction body of the old parse_eval_args, which keeps only the check and parse calls.
- tests/test_cli.py: new file.

## Workflows
- Default cli_evaluate path: setup_parser, then parse_eval_args runs check_argument_types before parse_args, so an untyped action raises ValueError before any command line is read.

## Documentation
- check_argument_types docstring: `Check to make sure all CLI args are typed, raises error if not`.

## Test requirements
- tests/test_cli.py: module-level plain pytest functions, no classes.
  - test_cli_parse_error: parser with `--model` typed str and `--tasks` untyped; check_argument_types raises ValueError (pytest.raises).
  - test_cli_parse_no_error: parser with `--model` and `--tasks` both typed str; check_argument_types returns without error.
- Build test parsers with add_argument directly; do not call setup_parser or parse_eval_args. Add no other tests and do not edit existing tests.
