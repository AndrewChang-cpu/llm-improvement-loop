CLI argument type enforcement at parser construction in lm_eval/__main__.py

## API contracts
- `check_argument_types(parser)`: module-level; takes an argparse.ArgumentParser; returns None. Iterate `_actions`, skipping actions whose dest is `help` or whose const is truthy. For any other action whose type is None, raise ValueError with message `Argument '<dest>' doesn't have a type specified.`
- `setup_parser()`: no parameters; returns a new unparsed ArgumentParser with RawTextHelpFormatter and all existing arguments.
- `parse_eval_args(parser)`: calls check_argument_types first, then returns parser.parse_args().
- `cli_evaluate(args=None)`: if args is falsy, build the parser with setup_parser and set args from parse_eval_args. A truthy args is used unchanged and unchecked.
- `--gen_kwargs` type is the built-in `dict`, not a str or converter. Any non-empty value fails with argparse's "invalid dict value" error; an empty value becomes {} and then raises AttributeError at `.strip()` in simple_parse_args_string.

## Implementation constraints
- Add `type` to `--model`, `--tasks`, `--model_args`, `--wandb_args` (str) and `--gen_kwargs` (dict), keeping other keywords. Leave other arguments unchanged; the six store_true flags stay untyped and are skipped by the const rule.
- Use argparse's type mechanism only: no manual checks, per-argument lists, parsed-value checks, or validation in cli_evaluate. Add no helpers beyond check_argument_types and setup_parser.
- Format and lint with ruff (isort `I`, ruff-format) at 88 columns.

## Module architecture
- Edit lm_eval/__main__.py and add tests/test_cli.py only; do not touch lm_eval/evaluator.py. Insert check_argument_types after `_int_or_none_list_arg_type` and before setup_parser. Function order: check_argument_types, setup_parser, parse_eval_args, cli_evaluate.

## Test requirements
- Create tests/test_cli.py; leave existing tests unchanged. Build parsers with argparse.ArgumentParser and RawTextHelpFormatter, calling only the public check_argument_types.
- test_cli_parse_error: `--model` typed str, `--tasks` untyped; expect ValueError.
- test_cli_parse_no_error: `--model` and `--tasks` both typed str; expect no exception.

## Documentation
- check_argument_types docstring is one line: `Check to make sure all CLI args are typed, raises error if not`.
