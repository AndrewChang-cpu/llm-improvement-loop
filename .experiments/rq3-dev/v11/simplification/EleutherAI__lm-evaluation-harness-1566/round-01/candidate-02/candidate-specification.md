Argument typing check for the lm-eval CLI parser (lm_eval/__main__.py)

## Workflows
1. cli_evaluate with falsy args: call setup_parser(), then parse_eval_args(parser). Otherwise use the given args unchanged, without the check.
2. parse_eval_args runs check_argument_types before parser.parse_args().

## API contracts
- setup_parser(): no parameters; returns an unparsed argparse.ArgumentParser with all CLI arguments; formatter_class is RawTextHelpFormatter.
- check_argument_types(parser): public, module-level; parser is an argparse.ArgumentParser; returns None.
- check_argument_types skips actions whose dest is "help" or whose const is truthy (store_true flags).
- For each other action with type None: raise ValueError with message: Argument '<dest>' doesn't have a type specified. No other exception type.
- Typed actions pass silently.
- parse_eval_args(parser): one parameter parser; calls check_argument_types(parser), then returns parser.parse_args() as argparse.Namespace.

## Module architecture
- lm_eval/__main__.py: place check_argument_types after _int_or_none_list_arg_type and before setup_parser.
- setup_parser holds the construction moved from parse_eval_args, same order, last argument --trust_remote_code.
- Add type=str to --model, --tasks, --model_args, --wandb_args; add type=dict to --gen_kwargs.
- Change no other argument attributes (names, defaults, help, metavar, choices).

## Implementation constraints
- Use argparse type declarations as the only typing mechanism: no validators, helpers, isinstance checks, TypeError, or checks in cli_evaluate or other modules.
- Add no imports.
- Format with ruff-format (pre-commit); line length 88.

## Documentation
- check_argument_types docstring summary: Check to make sure all CLI args are typed, raises error if not

## Test requirements
- File tests/test_cli.py; module-level functions; no classes.
- test_cli_parse_error: parser with typed --model and untyped --tasks; check_argument_types raises ValueError.
- test_cli_parse_no_error: parser with --model and --tasks both typed str; check_argument_types does not raise.
