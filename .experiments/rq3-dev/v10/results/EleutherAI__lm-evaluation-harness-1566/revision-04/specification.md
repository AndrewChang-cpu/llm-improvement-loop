CLI argument type declaration check (lm_eval/__main__.py)

## API contracts
- `setup_parser`: no parameters; returns `argparse.ArgumentParser`; builds and returns the parser without parsing.
- `check_argument_types`: parameter `parser`; returns `None`; public module-level function.
- `check_argument_types`: iterate `parser._actions` in order; skip actions with `dest` `help`; skip actions whose `const` is truthy; for the first other action whose `type` is `None`, raise `ValueError` with message `Argument '<dest>' doesn't have a type specified.`
- `check_argument_types`: returns `None` when all checked actions are typed; does not call `parse_args`.
- `parse_eval_args`: parameter `parser`, required, no default; returns `argparse.Namespace`; calls `check_argument_types(parser)`, then returns `parser.parse_args()`. Zero-argument form removed.
- `cli_evaluate`: parameter `args`, default `None`; when `args` is falsy, calls `setup_parser()`, then `parse_eval_args(parser)`. Gains no new raise and no validation before `simple_evaluate`.
- Add `type=str` to `--model`, `--tasks`, `--model_args`, `--wandb_args`.
- Add `type=dict` to `--gen_kwargs`. Deliberate: argparse applies `dict` to the raw string, so every non-empty value fails and base's `key=value` syntax is rejected. This is intended reference behavior; do not flag it as a regression; do not add a `str` type or catch the error.
- Keep all other arguments, defaults, and help text unchanged.

## Module architecture
- Change `lm_eval/__main__.py`; add `tests/test_cli.py`.
- Place `check_argument_types` after `_int_or_none_list_arg_type`, before `setup_parser`.
- No new imports. Do not edit `evaluator.py` or other modules.

## Implementation constraints
- Typing is enforced only by argparse `type=` declarations plus `check_argument_types`; no separate type list.
- Use argparse's native `type=`; no parallel validation path.
- Do not check parsed Namespace values; no `_check_arg_types`; no `TypeError` validation.
- Format changed files, including tests, with ruff format, line length 88.

## Workflows
- `check_argument_types` runs after `setup_parser` and before `parser.parse_args()`, inside `parse_eval_args`.
- An untyped action fails before any argv is parsed.
- `--gen_kwargs ''` yields `{}`; passed to `simple_evaluate` unchanged.

## Error handling
- Untyped action: `ValueError`; never `TypeError`.
- `--gen_kwargs` non-empty value: argparse prints `argument --gen_kwargs: invalid dict value: '<value>'`, exit status 2.

## Documentation
- `check_argument_types` docstring: `Check to make sure all CLI args are typed, raises error if not`.
- `setup_parser` has no docstring.

## Test requirements
- New `tests/test_cli.py`; module-level test functions only, no class.
- `test_cli_parse_error`: parser with `--model` typed `str` and `--tasks` untyped; `check_argument_types` raises `ValueError` under `pytest.raises`.
- `test_cli_parse_no_error`: parser with `--model` and `--tasks` both typed `str`; `check_argument_types` raises nothing.
- Both tests call `lm_eval.__main__.check_argument_types`.
