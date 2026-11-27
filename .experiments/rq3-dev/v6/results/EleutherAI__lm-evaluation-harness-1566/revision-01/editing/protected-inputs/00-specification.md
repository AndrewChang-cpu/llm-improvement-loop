CLI argument typing check and parser split in lm_eval/__main__.py

## API contracts
- `check_argument_types(parser)`: module-level; takes one argparse ArgumentParser; returns None; parses nothing.
- Iterates `parser._actions`; skips the action with dest `help` and any action with a truthy `const` (store_true flags).
- Any other action whose `type` is None raises `ValueError` with message `Argument '<dest>' doesn't have a type specified.`
- A fully typed parser passes silently.
- `setup_parser()`: takes no arguments; returns a new ArgumentParser with formatter_class RawTextHelpFormatter holding all add_argument calls moved from parse_eval_args; does not parse.
- `parse_eval_args(parser)`: takes the parser as its only argument; calls check_argument_types(parser) first, then returns parser.parse_args().
- `cli_evaluate(args=None)`: when args is falsy, calls setup_parser, then passes the result to parse_eval_args. Otherwise unchanged. setup_parser is called from cli_evaluate, not parse_eval_args.
- add_argument `type=` added to exactly: `--model` str, `--tasks` str, `--model_args` str, `--wandb_args` str, `--gen_kwargs` dict.
- `--gen_kwargs` type dict is reference behavior and intended; do not substitute str.
- Keep every other flag, default, and help text unchanged.

## Implementation constraints
- argparse `type=` plus check_argument_types is the only typing mechanism; add no type table and no isinstance or value checks.
- Leave cli_evaluate unchanged except the falsy-args branch.
- Format with ruff-format at its default 88-column width.

## Module architecture
- Edit only lm_eval/__main__.py: check_argument_types after parse_value; then setup_parser, parse_eval_args, cli_evaluate.

## Documentation
- check_argument_types docstring: triple-quoted, single line `Check to make sure all CLI args are typed, raises error if not`.

## Error handling
- This feature raises no TypeError; the only error it raises is the ValueError above.

## Test requirements
- New file tests/test_cli.py; add no other test files; change no existing tests.
- test_cli_parse_error: parser with `--model` typed str and `--tasks` untyped; check_argument_types raises ValueError.
- test_cli_parse_no_error: parser with `--model` and `--tasks` both typed str; check_argument_types raises nothing.
- Both tests use a bare argparse.ArgumentParser and call lm_eval.__main__.check_argument_types.
