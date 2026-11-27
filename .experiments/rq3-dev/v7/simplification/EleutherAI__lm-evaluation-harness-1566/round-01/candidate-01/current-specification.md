CLI argument type enforcement at parser construction in lm_eval/__main__.py

## API contracts
- `check_argument_types`: module-level function; one parameter `parser` (argparse.ArgumentParser); returns None.
- It iterates the parser's `_actions` list; skips an action whose dest is `help` or whose const is truthy.
- For any other action whose type is None, raises ValueError with message `Argument '<dest>' doesn't have a type specified.`, where `<dest>` is the action's dest.
- `setup_parser`: no parameters; returns a new argparse.ArgumentParser with formatter class RawTextHelpFormatter and all existing arguments, unparsed.
- `parse_eval_args`: one parameter `parser`; calls `check_argument_types` on it first, then returns the result of parser.parse_args().
- `cli_evaluate`: parameter `args`, default None. If args is falsy, builds the parser with `setup_parser`, then sets args from `parse_eval_args`. A truthy args is used unchanged, unchecked.
- `--gen_kwargs`: its type is the built-in `dict`. Reproduce this exactly; do not add a str type or converter.
- Observable `--gen_kwargs` behavior: any non-empty value fails in argparse with its "invalid dict value" error.
- An empty value becomes {}, which then raises AttributeError at `.strip()` in simple_parse_args_string.

## Implementation constraints
- Add `type` to five existing arguments, keeping their other keywords: `--model`, `--tasks`, `--model_args`, `--wandb_args` as str; `--gen_kwargs` as dict.
- Leave all other arguments unchanged; the six store_true flags stay untyped and are skipped by the const rule.
- Raise ValueError, not TypeError.
- Use argparse's type mechanism only; no manual type checks, no per-argument list, no checks on parsed values, no validation in cli_evaluate.
- Add no helper functions beyond check_argument_types and setup_parser.
- Format and lint with ruff: isort rules (`I`) and ruff-format; no line length configured, so 88 columns.

## Module architecture
- Edit lm_eval/__main__.py and add tests/test_cli.py; no other files, including lm_eval/evaluator.py.
- Insert check_argument_types after `_int_or_none_list_arg_type` and before setup_parser.
- Function order: check_argument_types, setup_parser, parse_eval_args, cli_evaluate.

## Test requirements
- New file tests/test_cli.py; existing tests unchanged.
- test_cli_parse_error: parser with `--model` typed str and `--tasks` untyped; check_argument_types raises ValueError.
- test_cli_parse_no_error: `--model` and `--tasks` both typed str; no exception raised.
- Build test parsers with argparse.ArgumentParser and formatter class RawTextHelpFormatter; call the public check_argument_types only.

## Documentation
- check_argument_types docstring is one line: `Check to make sure all CLI args are typed, raises error if not`.
