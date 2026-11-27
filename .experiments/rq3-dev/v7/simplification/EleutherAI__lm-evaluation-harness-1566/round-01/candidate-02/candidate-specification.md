CLI argument type enforcement in lm_eval/__main__.py

## API contracts
- `check_argument_types`: module-level; one parameter `parser` (argparse.ArgumentParser); returns None.
- Iterates `_actions`; skips actions whose dest is `help` or whose const is truthy.
- For other actions with type None, raises ValueError with message `Argument '<dest>' doesn't have a type specified.`, where `<dest>` is the action's dest.
- `setup_parser`: no parameters; returns a new unparsed argparse.ArgumentParser with RawTextHelpFormatter formatter class and all existing arguments.
- `parse_eval_args`: one parameter `parser`; calls `check_argument_types` first, then returns `parser.parse_args()`.
- `cli_evaluate`: parameter `args`, default None. If args is falsy, builds the parser with `setup_parser` and sets args from `parse_eval_args`. Truthy args are used unchanged and unchecked.
- `--gen_kwargs` type is built-in `dict`; reproduce exactly; add no converter. Non-empty values fail with argparse's "invalid dict value" error; empty values become {} and raise AttributeError at `.strip()` in simple_parse_args_string.

## Implementation constraints
- Add `type` to five existing arguments, keeping other keywords: `--model`, `--tasks`, `--model_args`, `--wandb_args` as str; `--gen_kwargs` as dict.
- Leave other arguments unchanged; the six store_true flags stay untyped, skipped by the const rule.
- Raise ValueError, not TypeError.
- Use only argparse's type mechanism: no manual checks, per-argument lists, checks on parsed values, or validation in cli_evaluate.
- No helpers beyond check_argument_types and setup_parser.
- Format and lint with ruff (`I` isort rules, ruff-format), 88 columns.

## Module architecture
- Edit lm_eval/__main__.py and add tests/test_cli.py; do not touch lm_eval/evaluator.py.
- Insert check_argument_types after `_int_or_none_list_arg_type` and before setup_parser.
- Function order: check_argument_types, setup_parser, parse_eval_args, cli_evaluate.

## Test requirements
- New tests/test_cli.py; existing tests unchanged.
- test_cli_parse_error: `--model` typed str, `--tasks` untyped; check_argument_types raises ValueError.
- test_cli_parse_no_error: `--model` and `--tasks` both typed str; no exception.
- Build parsers with argparse.ArgumentParser and RawTextHelpFormatter; call only check_argument_types.

## Documentation
- `check_argument_types` docstring, one line: `Check to make sure all CLI args are typed, raises error if not`.
