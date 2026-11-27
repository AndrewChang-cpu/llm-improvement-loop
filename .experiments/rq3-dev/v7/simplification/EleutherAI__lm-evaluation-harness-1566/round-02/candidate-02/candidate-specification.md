CLI argument type enforcement in lm_eval/__main__.py

## API contracts
- `check_argument_types(parser)`: takes an argparse.ArgumentParser; returns None. Iterate `_actions`, skipping actions whose dest is `help` or whose const is truthy. For any other action whose type is None, raise ValueError: `Argument '<dest>' doesn't have a type specified.`
- `setup_parser()`: returns a new unparsed ArgumentParser with RawTextHelpFormatter and all existing arguments.
- `parse_eval_args(parser)`: calls check_argument_types, then returns parser.parse_args().
- `cli_evaluate(args=None)`: if args is falsy, build the parser with setup_parser and set args from parse_eval_args. A truthy args is used unchanged.
- `--gen_kwargs` type is the built-in `dict`. Non-empty values fail with argparse's "invalid dict value" error; empty values become {} and raise AttributeError at `.strip()` in simple_parse_args_string.

## Implementation constraints
- Add `type` to `--model`, `--tasks`, `--model_args`, `--wandb_args` (str) and `--gen_kwargs` (dict). The six store_true flags stay untyped and are skipped by the const rule.
- Use only argparse's type mechanism; add no checks in cli_evaluate and no helpers beyond the two named functions.
- Pass ruff lint and format at 88 columns.

## Module architecture
- Edit only lm_eval/__main__.py and add tests/test_cli.py; do not touch lm_eval/evaluator.py. Insert check_argument_types after `_int_or_none_list_arg_type` and before setup_parser. Function order: check_argument_types, setup_parser, parse_eval_args, cli_evaluate.

## Test requirements
- Leave existing tests unchanged. Build parsers with argparse.ArgumentParser and RawTextHelpFormatter; call only check_argument_types.
- test_cli_parse_error: `--model` typed str, `--tasks` untyped; expect ValueError.
- test_cli_parse_no_error: `--model` and `--tasks` both typed str; expect no exception.

## Documentation
- check_argument_types docstring is one line: `Check to make sure all CLI args are typed, raises error if not`.
