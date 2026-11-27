CLI argument type enforcement at parser construction in lm_eval/__main__.py

## API contracts
- `check_argument_types(parser)`: public module-level function in `lm_eval/__main__.py`; one positional parameter `parser`, an `argparse.ArgumentParser`; returns None.
- `check_argument_types` iterates `parser._actions`; skips an action whose dest is `help` or whose `const` is truthy.
- For every other action with `type` None, raise `ValueError` with message `Argument '<dest>' doesn't have a type specified.`, `<dest>` being the action's dest.
- `setup_parser()`: no parameters; returns the `argparse.ArgumentParser` with all existing arguments, unparsed.
- `parse_eval_args(parser)`: one positional parameter `parser`, an `argparse.ArgumentParser`; calls `check_argument_types(parser)`, then returns `parser.parse_args()`.
- `cli_evaluate(args=None)`: if `args` is falsy, builds the parser with `setup_parser()` and sets `args` to `parse_eval_args(parser)`; a truthy `args` is used unchanged with no check.
- `--gen_kwargs` uses `type=dict`, so argparse calls `dict` on the raw string. A non-empty string fails with argparse's invalid-value error. This is intended reference behavior, not a defect: do not add a string converter.

## Implementation constraints
- Add `type=` to five existing arguments, keeping their other keywords: `--model` str, `--tasks` str, `--model_args` str, `--wandb_args` str, `--gen_kwargs` dict (see API contracts).
- Leave all other arguments unchanged; the six `store_true` flags stay untyped and are skipped by the const rule.
- Raise `ValueError`, not `TypeError`, matching the module's existing CLI validation.
- Use argparse's `type=` mechanism only; no hand-written type checks.
- No validation in `cli_evaluate`, no checks on parsed Namespace values, no per-argument isinstance list.
- Do not change `lm_eval/evaluator.py` or `simple_evaluate`.
- Add no helper functions beyond `check_argument_types` and `setup_parser`.
- Format and lint with ruff per pyproject (`tool.ruff.lint`, pre-commit ruff-format); no line length is set, so the 88-column default applies.

## Module architecture
- Edit `lm_eval/__main__.py` and add `tests/test_cli.py`; no other files.
- Place `check_argument_types` after `_int_or_none_list_arg_type` and before `setup_parser`.
- Final order: `check_argument_types`, `setup_parser`, `parse_eval_args`, `cli_evaluate`.

## Test requirements
- New file `tests/test_cli.py`; existing tests are not changed.
- `test_cli_parse_error`: parser with `--model` typed str and `--tasks` untyped; `check_argument_types` raises `ValueError`.
- `test_cli_parse_no_error`: parser with `--model` and `--tasks` both typed str; no exception raised.
- Build test parsers directly with `argparse.ArgumentParser`; call the public `check_argument_types`; do not test private helpers.

## Documentation
- `check_argument_types` docstring is one line: `Check to make sure all CLI args are typed, raises error if not`.
