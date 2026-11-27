CLI argument typing check and parser setup split in lm_eval/__main__.py

## API contracts
- `check_argument_types(parser)`: public module-level function taking an `argparse.ArgumentParser`; returns None. Walk actions in order. Skip the `help` action. Skip actions whose const is truthy (store_true flags); store_false (const False) is not skipped. For any other action whose type is None, raise ValueError with message `Argument '<dest>' doesn't have a type specified.`, using the first such action. Otherwise return silently.
- `setup_parser()` -> `argparse.ArgumentParser`: builds and returns the full CLI parser, matching the base parse_eval_args parser's arguments, flags, defaults, choices, metavars, and help text, plus the type declarations below. Does not parse.
- Type declarations added in setup_parser (argparse type only): `--model`/`-m` str; `--tasks`/`-t` str; `--model_args`/`-a` str; `--wandb_args` str; `--gen_kwargs` dict. Keep dict: argparse calls dict on the command-line string, so `temperature=0` fails with argparse's invalid-dict error, and an empty string yields an empty dict. Do not change it to str or add string parsing. All other arguments are unchanged.
- `parse_eval_args(parser)` -> `argparse.Namespace`: takes the parser from setup_parser. Calls check_argument_types first, then returns the parser's parse_args result.
- `cli_evaluate(args=None)`: when args is falsy, sets parser to setup_parser(), then args to parse_eval_args(parser). Otherwise unchanged: no type or value validation, no isinstance checks, no TypeError.

## Implementation constraints
- Typing is enforced only through each argparse action's type attribute, read by check_argument_types. Do not add a separate expected-types table, a Namespace-level validator, or a helper replacing check_argument_types.
- Add no imports or dependencies. Format with ruff format at default line length 88; lint with ruff isort rules. Long help string literals stay as they are.

## Module architecture
- lm_eval/__main__.py, in order: parse_value (unchanged), check_argument_types, setup_parser, parse_eval_args, cli_evaluate. setup_parser takes the old parser-construction code; parse_eval_args keeps only the check and parse calls.
- tests/test_cli.py: new file.

## Workflows
- Default cli_evaluate path: check_argument_types runs before parser.parse_args, so untyped arguments fail before any command line is read.

## Documentation
- check_argument_types docstring: `Check to make sure all CLI args are typed, raises error if not`.

## Test requirements
- tests/test_cli.py: module-level plain pytest functions, no classes.
  - test_cli_parse_error: parser with `--model` typed str and `--tasks` untyped; check_argument_types raises ValueError (pytest.raises).
  - test_cli_parse_no_error: parser with `--model` and `--tasks` both typed str; check_argument_types returns without error.
- Build test parsers with add_argument directly; do not call setup_parser or parse_eval_args.
- Add no other tests. Do not edit existing tests.
