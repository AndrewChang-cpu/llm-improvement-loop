Typing check in lm_eval/__main__.py

## Workflows
1. cli_evaluate with falsy args: call setup_parser(), then parse_eval_args(parser); otherwise use given args unchanged, skipping the typing check.

## API contracts
- setup_parser(): no parameters; returns unparsed argparse.ArgumentParser with all CLI arguments, using RawTextHelpFormatter.
- check_argument_types(parser): public, module-level, returns None. Skip dest "help" and truthy-const (store_true) actions. Any other action with type None raises ValueError: Argument '<dest>' doesn't have a type specified. Typed actions pass; no other exception type.
- parse_eval_args(parser): calls check_argument_types(parser), then returns parser.parse_args() as argparse.Namespace.

## Module architecture
- Place check_argument_types between _int_or_none_list_arg_type and setup_parser.
- Move parser construction from parse_eval_args into setup_parser, keeping order.
- Add type=str to --model, --tasks, --model_args, --wandb_args; type=dict to --gen_kwargs. Change nothing else.

## Implementation constraints
- Use argparse type declarations only: no validators, helpers, imports, isinstance checks, or new exceptions.
- Format with ruff-format, line length 88.

## Documentation
- check_argument_types docstring summary: Check to make sure all CLI args are typed, raises error if not

## Test requirements
- Add module-level functions (no classes) to tests/test_cli.py.
- test_cli_parse_error: parser with typed --model and untyped --tasks; check_argument_types raises ValueError.
- test_cli_parse_no_error: parser with --model and --tasks both typed str; check_argument_types does not raise.
