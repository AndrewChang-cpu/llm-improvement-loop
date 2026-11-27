Argument typing check for lm-eval CLI (lm_eval/__main__.py)

## Workflows
1. cli_evaluate with falsy args: call setup_parser(), then parse_eval_args(parser); otherwise use given args unchanged.
2. parse_eval_args runs check_argument_types before parse_args(); untyped arguments raise first.
3. The typing check never runs on args passed into cli_evaluate.

## API contracts
- setup_parser(): no parameters; returns an unparsed argparse.ArgumentParser with all CLI arguments, using RawTextHelpFormatter.
- check_argument_types(parser): public, module-level, returns None. Skip actions with dest "help" or truthy const (store_true flags). Any other action with type None raises ValueError: Argument '<dest>' doesn't have a type specified. Typed actions pass silently; raise no other exception type.
- parse_eval_args(parser): calls check_argument_types(parser) and returns parser.parse_args() as argparse.Namespace.

## Module architecture
- Place check_argument_types after _int_or_none_list_arg_type and before setup_parser.
- Move parser construction from parse_eval_args into setup_parser, keeping argument order.
- Add type=str to --model, --tasks, --model_args, --wandb_args; type=dict to --gen_kwargs. Change no other argument attributes.

## Implementation constraints
- Use argparse type declarations only: no validators, helpers, isinstance checks, imports, or new checks/exceptions anywhere.
- Format with ruff-format (pre-commit), line length 88.

## Documentation
- check_argument_types docstring summary: Check to make sure all CLI args are typed, raises error if not

## Test requirements
- File tests/test_cli.py; module-level functions; no classes.
- test_cli_parse_error: parser with typed --model and untyped --tasks; check_argument_types raises ValueError.
- test_cli_parse_no_error: parser with --model and --tasks both typed str; check_argument_types does not raise.
