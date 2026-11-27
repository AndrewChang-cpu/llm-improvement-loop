CLI argument typing check and parser setup split in lm_eval/__main__.py

## API contracts
- `check_argument_types(parser)`: public module-level function taking an `argparse.ArgumentParser`; returns None. Walk the parser's actions in order. Skip the `help` action and actions with a truthy const (store_true flags); store_false (const False) is not skipped. For each other action whose type is None, raise ValueError at the first one with message `Argument '<dest>' doesn't have a type specified.`, where dest is action.dest. Otherwise return silently.
- `setup_parser()` returns an `argparse.ArgumentParser`: the full CLI parser with the same arguments, flags, defaults, choices, metavars, and help text as the base parse_eval_args parser, plus the type declarations below. Does not parse.
- Add these argparse types in setup_parser: `--model`/`-m` str; `--tasks`/`-t` str; `--model_args`/`-a` str; `--wandb_args` str; `--gen_kwargs` dict. Keep dict for `--gen_kwargs`: argparse calls the dict constructor on the string, so `temperature=0` fails with argparse's invalid-dict error and an empty string yields an empty dict. Do not change it to str or add string parsing. All other arguments are unchanged.
- `parse_eval_args(parser)` returns an `argparse.Namespace`: takes the parser from setup_parser. Calls check_argument_types first, then returns the parser's parse_args result.
- `cli_evaluate(args=None)`: when args is falsy, sets parser = setup_parser(), then args = parse_eval_args(parser). No other validation is added.

## Implementation constraints
- Enforce typing only through each action's argparse type, read by check_argument_types. Do not add a separate type table, a Namespace-level validator, or a helper replacing check_argument_types.
- Untyped arguments raise ValueError. No TypeError in this change.
- Existing types (int, float, str.upper, partial seed, etc.) stay unchanged. Add no imports or dependencies.
- Format with ruff at default line length 88, lint with isort rules. Keep long help strings as they are.

## Module architecture
- lm_eval/__main__.py, in order: parse_value (unchanged), check_argument_types, setup_parser, parse_eval_args, cli_evaluate. setup_parser takes the parser-construction body of the old parse_eval_args, which keeps only the check and parse calls.
- tests/test_cli.py: new file.

## Workflows
- Default cli_evaluate path: setup_parser, then parse_eval_args runs check_argument_types before parser.parse_args, so an untyped action raises ValueError before reading the command line.

## Documentation
- check_argument_types docstring: `Check to make sure all CLI args are typed, raises error if not`.

## Test requirements
- tests/test_cli.py: module-level plain pytest functions, no classes.
  - test_cli_parse_error: parser with `--model` typed str and `--tasks` untyped; check_argument_types raises ValueError (pytest.raises).
  - test_cli_parse_no_error: parser with `--model` and `--tasks` both typed str; check_argument_types returns without error.
- Build test parsers with add_argument directly; do not call setup_parser or parse_eval_args.
- Add no other tests (none for private helpers, cli_evaluate, or parse_eval_args). Do not edit existing tests.
