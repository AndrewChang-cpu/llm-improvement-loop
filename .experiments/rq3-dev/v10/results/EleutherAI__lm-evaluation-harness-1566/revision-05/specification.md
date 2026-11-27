CLI argument type declaration check (lm_eval/__main__.py)

## API contracts
- `check_argument_types(parser)`: public module-level; returns `None`; does not call `parse_args`.
- `check_argument_types`: iterate `parser._actions` in order; skip `dest` `help`; skip actions with truthy `const`; first other action with `type` `None` raises `ValueError` with message `Argument '<dest>' doesn't have a type specified.`
- `setup_parser()` -> `argparse.ArgumentParser`; no parameters; builds and returns the parser without parsing.
- `parse_eval_args(parser)` -> `argparse.Namespace`; `parser` required, no default; calls `check_argument_types(parser)`, returns `parser.parse_args()`. Zero-argument form removed.
- `cli_evaluate(args=None)`: when `args` is falsy, calls `setup_parser()` then `parse_eval_args(parser)`; no new raise or validation before `simple_evaluate`.
- `--model`, `--tasks`, `--model_args`, `--wandb_args`: add `type=str`.
- `--gen_kwargs`: add `type=dict`. Intended reference behavior; do not treat as a regression. Failure modes in Error handling.
- Other arguments, defaults, and help text unchanged.

## Module architecture
- Change `lm_eval/__main__.py`; add `tests/test_cli.py`.
- `check_argument_types`: after `_int_or_none_list_arg_type`, before `setup_parser`.
- No new imports; do not edit `evaluator.py` or other modules.

## Implementation constraints
- Typing enforced only by argparse `type=` plus `check_argument_types`; no separate type list.
- Use argparse's native `type=`; no parallel validation path.
- Do not check parsed Namespace values; no `_check_arg_types`.
- Format changed files, including tests, with ruff format, line length 88.

## Workflows
- `check_argument_types` runs after `setup_parser`, before `parser.parse_args()`, inside `parse_eval_args`.
- An untyped action fails before any argv is parsed.
- `--gen_kwargs ''` yields `{}`; passed to `simple_evaluate` unchanged.

## Error handling
- Untyped action: `ValueError`; never `TypeError`.
- Non-empty `--gen_kwargs` value: argparse prints `argument --gen_kwargs: invalid dict value: '<value>'`, exit status 2.

## Documentation
- `check_argument_types` docstring: `Check to make sure all CLI args are typed, raises error if not`.
- `setup_parser` has no docstring.

## Test requirements
- New `tests/test_cli.py`; module-level test functions only, no class.
- `test_cli_parse_error`: parser with `--model` typed `str` and `--tasks` untyped; `check_argument_types` raises `ValueError` under `pytest.raises`.
- `test_cli_parse_no_error`: parser with `--model` and `--tasks` both typed `str`; `check_argument_types` raises nothing.
- Both tests call `lm_eval.__main__.check_argument_types`.
