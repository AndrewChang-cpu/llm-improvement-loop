CLI argument type enforcement at parser construction in lm_eval/__main__.py

## API contracts
- `check_argument_types`: module-level; parameter `parser` (argparse.ArgumentParser); returns None.
- It iterates the parser's `_actions`; skips an action whose dest is `help` or whose const is truthy.
- Other actions whose type is None raise ValueError: `Argument '<dest>' doesn't have a type specified.`
- `setup_parser`: no parameters; returns an unparsed argparse.ArgumentParser using RawTextHelpFormatter with all existing arguments.
- `parse_eval_args`: parameter `parser`; calls `check_argument_types` first, then returns parser.parse_args().
- `cli_evaluate`: parameter `args`, default None. If falsy, builds the parser with `setup_parser`, then sets args from `parse_eval_args`; truthy args pass through unchanged.
- `--gen_kwargs` type is the built-in `dict`. Do not add a str type or converter. Non-empty values fail argparse's "invalid dict value" error; an empty value becomes {} and then raises AttributeError at `.strip()` in simple_parse_args_string.

## Implementation constraints
- Add `type` to five existing arguments, keeping other keywords: `--model`, `--tasks`, `--model_args`, `--wandb_args` as str; `--gen_kwargs` as dict.
- Leave other arguments unchanged; the six store_true flags stay untyped, skipped by the const rule.
- Raise ValueError, not TypeError.
- Use only argparse's type mechanism: no manual type checks, per-argument lists, checks on parsed values, or validation in cli_evaluate.
- Add no helper functions beyond check_argument_types and setup_parser.
- Format and lint with ruff (isort rule `I`, ruff-format), using 88 columns.

## Module architecture
- Edit lm_eval/__main__.py and add tests/test_cli.py only.
- Insert check_argument_types after `_int_or_none_list_arg_type` and before setup_parser.
- Function order: check_argument_types, setup_parser, parse_eval_args, cli_evaluate.

## Test requirements
- New file tests/test_cli.py; existing tests unchanged.
- test_cli_parse_error: parser with `--model` typed str and `--tasks` untyped; check_argument_types raises ValueError.
- test_cli_parse_no_error: `--model` and `--tasks` both typed str; no exception raised.
- Build parsers with argparse.ArgumentParser using RawTextHelpFormatter; call only the public check_argument_types.

## Documentation
- check_argument_types docstring is one line: `Check to make sure all CLI args are typed, raises error if not`.
