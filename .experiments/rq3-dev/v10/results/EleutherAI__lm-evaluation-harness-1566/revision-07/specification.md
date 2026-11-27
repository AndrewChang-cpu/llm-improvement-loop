CLI argument type declaration check (lm_eval/__main__.py)

## API contracts
- `check_argument_types`: module-level; one parameter `parser`, annotated `argparse.ArgumentParser`; returns nothing.
- `check_argument_types`: iterates the parser's actions in order; skips dest `help` and actions with truthy `const`.
- `check_argument_types`: first other action whose `type` is None raises `ValueError`; message `Argument '<dest>' doesn't have a type specified.`
- `setup_parser`: no parameters; returns `argparse.ArgumentParser`; builds the parser only, never parses.
- `parse_eval_args`: one required parameter `parser`, annotated `argparse.ArgumentParser`; no default; returns `argparse.Namespace`.
- `parse_eval_args`: calls `check_argument_types` on `parser`, then returns `parser.parse_args()`. Zero-argument form removed.
- `cli_evaluate`: when `args` is falsy, calls `setup_parser`, then `parse_eval_args` on the result; no other new validation.
- Add `type=str` to `--model`, `--tasks`, `--model_args`, `--wandb_args`.
- Add `type=dict` to `--gen_kwargs`; intended; never `str`.

## Module architecture
- Change `lm_eval/__main__.py`; add `tests/test_cli.py`; no other file.
- Order: `check_argument_types` after `_int_or_none_list_arg_type`; then `setup_parser`, `parse_eval_args`, `cli_evaluate`.

## Implementation constraints
- Enforce types only through argparse `type` plus `check_argument_types`; no separate list of typed names.
- Read `parser._actions` only; do not inspect parsed Namespace values.
- No new imports.
- Keep each existing `add_argument` call's keywords; add `type` only to the listed arguments.
- Never repeat a keyword in one `add_argument` call.
- `--cache_requests` already has `type=str`; do not add a second `type`.
- Format changed files, including tests, with ruff format, line length 88.

## Workflows
- `parse_eval_args` runs `check_argument_types` before `parser.parse_args()`; an untyped action fails before argv is parsed.
- `--gen_kwargs ''` yields `{}`.

## Error handling
- Untyped action raises `ValueError`; never `TypeError`.
- Non-empty `--gen_kwargs` value: argparse reports `invalid dict value`, exit status 2; intended.

## Documentation
- `check_argument_types` docstring: `Check to make sure all CLI args are typed, raises error if not`.
- `setup_parser` has no docstring.

## Test requirements
- New `tests/test_cli.py`; module-level test functions only; no class.
- Each test function has a one-line docstring, as listed below.
- `test_cli_parse_error`: docstring `Assert error raised if cli args argument doesn't have type`; parser with `--model` typed `str` and `--tasks` untyped; `check_argument_types` raises `ValueError` under `pytest.raises`.
- `test_cli_parse_no_error`: docstring `Assert typed arguments are parsed correctly`; `--model` and `--tasks` both typed `str`; `check_argument_types` raises nothing.
- Both tests call `check_argument_types` through `lm_eval.__main__`.
