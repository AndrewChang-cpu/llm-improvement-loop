CLI argument typing check and parser setup split in lm_eval/__main__.py

## API contracts
- `check_argument_types(parser)`: public module-level function; takes an `argparse.ArgumentParser`; returns None. Walk the parser's actions in order. Skip the action whose dest is `help`. Skip actions whose const is truthy (store_true flags); store_false (const False) is not skipped. For each other action whose type is None, raise ValueError with message `Argument '<dest>' doesn't have a type specified.` (dest = action.dest), at the first such action. Otherwise return silently.
- `setup_parser()` -> `argparse.ArgumentParser`: builds and returns the full CLI parser with the same arguments, flags, defaults, choices, metavars, and help text as the base parse_eval_args parser, plus the type declarations below. Does not parse.
- Type declarations added in setup_parser (argparse type only): `--model`/`-m` str; `--tasks`/`-t` str; `--model_args`/`-a` str; `--wandb_args` str; `--gen_kwargs` dict. `--gen_kwargs` dict is the intended type: argparse calls the dict constructor on the command-line string, so a non-empty value such as `temperature=0` fails at parse time with argparse's invalid-dict error, and an empty string yields an empty dict. Keep dict; do not change it to str or add string parsing to it. All other arguments are unchanged.
- `parse_eval_args(parser)` -> `argparse.Namespace`: single required parameter, the parser from setup_parser. Calls check_argument_types on the parser first, then returns the result of the parser's parse_args.
- `cli_evaluate(args=None)`: when args is falsy, sets parser = setup_parser(), then args = parse_eval_args(parser). No other change: no type or value validation of args, no isinstance checks, no TypeError.

## Implementation constraints
- Typing is enforced only through argparse's per-action type attribute, read by check_argument_types. Do not add a separate table of expected types, a Namespace-level validator, or a private helper that replaces check_argument_types.
- Untyped arguments raise ValueError. No TypeError in this change.
- Existing type declarations (int, float, str.upper, partial seed, etc.) are unchanged.
- Add no imports and no dependencies.
- Format with ruff format at default line length 88; ruff lint with isort rules. Long help string literals stay as they are.

## Module architecture
- lm_eval/__main__.py, in order: parse_value (unchanged), check_argument_types, setup_parser, parse_eval_args, cli_evaluate. setup_parser takes over the parser-construction body of the old parse_eval_args; parse_eval_args keeps only the check and parse calls.
- tests/test_cli.py: new file.

## Workflows
- Default path of cli_evaluate: setup_parser, then parse_eval_args runs check_argument_types before parser.parse_args, so an untyped action raises ValueError before any command line is read.

## Documentation
- check_argument_types docstring: `Check to make sure all CLI args are typed, raises error if not`.

## Test requirements
- tests/test_cli.py: module-level plain pytest functions, no classes.
  - test_cli_parse_error: parser with `--model` typed str and `--tasks` untyped; check_argument_types raises ValueError (pytest.raises).
  - test_cli_parse_no_error: parser with `--model` and `--tasks` both typed str; check_argument_types returns without error.
- Build test parsers with add_argument directly; do not call setup_parser or parse_eval_args.
- Add no other tests (none for private helpers, cli_evaluate, or parse_eval_args). Do not edit existing tests.
