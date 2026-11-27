CLI argument type declaration check (lm_eval/__main__.py)

## API contracts
- `setup_parser()` -> `argparse.ArgumentParser`; builds and returns the parser; parses nothing. Docstring: "Build the argument parser for `lm-eval`, without parsing any arguments."
- `check_argument_types(parser)` -> `None`; public module-level function.
- `check_argument_types`: iterate parser actions in order; skip `dest` == `help`; skip actions whose `const` is truthy; for each other action with `type` None, raise `ValueError` with message `Argument '<dest>' doesn't have a type specified.` for the first such action.
- `check_argument_types`: returns `None` when all checked actions are typed; does not call `parse_args`.
- `parse_eval_args(parser)` -> `argparse.Namespace`; `parser` required, no default; calls `check_argument_types(parser)`, then returns `parser.parse_args()`.
- Zero-argument `parse_eval_args()` no longer supported.
- `cli_evaluate(args=None)`: when `args` is falsy, call `setup_parser()`, then `parse_eval_args(parser)`. No other change.
- Add `type=str` to `--model`, `--tasks`, `--model_args`, `--wandb_args`.
- Add `type=dict` to `--gen_kwargs`; intended, keep as-is.
- Keep all other arguments, defaults, and help text unchanged.

## Module architecture
- Change `lm_eval/__main__.py`; add new `tests/test_cli.py`.
- Place `check_argument_types` after `_int_or_none_list_arg_type`, before `setup_parser`.
- No new imports. Do not edit `evaluator.py` or other modules.

## Implementation constraints
- Typing is enforced only by argparse `type=` declarations plus `check_argument_types`.
- Do not add any check of parsed Namespace values; no `_check_arg_types`, no `TypeError` validation.
- `cli_evaluate` gains no new raise and no validation before `simple_evaluate`.
- Format changed files, including tests, with ruff format at default line length 88.

## Workflows
- `check_argument_types` runs after `setup_parser` and before `parser.parse_args()`.
- An untyped action makes parsing fail before any argv is parsed.

## Error handling
- Untyped action raises `ValueError`; never `TypeError`.

## Documentation
- `check_argument_types` docstring: "Check to make sure all CLI args are typed, raises error if not".

## Test requirements
- New file `tests/test_cli.py`; module-level functions only, no class.
- `test_cli_parse_error`: parser with `--model` typed `str` and `--tasks` untyped; `check_argument_types` raises `ValueError` under `pytest.raises`.
- `test_cli_parse_no_error`: parser with `--model` and `--tasks` both typed `str`; `check_argument_types` raises nothing.
- Call `lm_eval.__main__.check_argument_types` in both tests.
