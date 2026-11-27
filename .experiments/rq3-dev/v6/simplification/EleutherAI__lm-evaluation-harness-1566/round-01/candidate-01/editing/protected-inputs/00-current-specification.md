CLI argument typing check and parser split in lm_eval/__main__.py

## API contracts
- `check_argument_types(parser)`: module-level; one argparse ArgumentParser; returns None; parses nothing.
- Iterate `parser._actions` (argparse's private action list); skip dest `help` and any action with truthy `const`.
- Any other action with `type` None raises `ValueError` with message `Argument '<dest>' doesn't have a type specified.`
- A fully typed parser passes silently. No TypeError is raised anywhere; ValueError is the only error this feature raises.
- `setup_parser()`: no arguments; returns a new ArgumentParser with formatter_class `argparse.RawTextHelpFormatter` holding all moved add_argument calls; does not parse.
- `parse_eval_args(parser)`: one parameter; calls `check_argument_types(parser)`, then returns `parser.parse_args()`.
- `cli_evaluate(args=None)`: only when args is falsy, calls `setup_parser()`, then `parse_eval_args(parser)`; otherwise unchanged.
- Add argparse `type` to exactly: `--model`, `--tasks`, `--model_args`, `--wandb_args` as `str`; `--gen_kwargs` as builtin `dict`.
- `--gen_kwargs` uses builtin `dict`: `key=value` strings fail argparse (`invalid dict value`, exit 2); intended; do not use `str`.
- Keep every other flag, default, and help text unchanged.

## Implementation constraints
- argparse `type` plus check_argument_types is the only typing mechanism; add no type table, isinstance, or value checks.
- Leave cli_evaluate unchanged except the falsy-args branch.
- Format with ruff-format (pre-commit pins v0.2.2) at its default 88-column width.

## Module architecture
- Source change in lm_eval/__main__.py only, in this order: `_int_or_none_list_arg_type`, check_argument_types, setup_parser, parse_eval_args, cli_evaluate.

## Documentation
- check_argument_types docstring: triple-quoted, multi-line form, with the text `Check to make sure all CLI args are typed, raises error if not` on its own line.

## Test requirements
- New file tests/test_cli.py; add no other test files; change no existing tests.
- Both tests use a bare `argparse.ArgumentParser(formatter_class=argparse.RawTextHelpFormatter)` and call `lm_eval.__main__.check_argument_types`.
- test_cli_parse_error: `--model` typed str, `--tasks` untyped; expects ValueError.
- test_cli_parse_no_error: `--model` and `--tasks` both typed str; expects no exception.
