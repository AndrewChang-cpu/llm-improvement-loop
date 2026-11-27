Argument typing check (lm_eval/__main__.py)

## Workflows
1. cli_evaluate with falsy args: call setup_parser(), then parse_eval_args(parser); otherwise use given args unchanged.
2. parse_eval_args runs check_argument_types before parse_args(), so untyped arguments raise first.

## API contracts
- setup_parser(): no parameters; returns unparsed argparse.ArgumentParser with all CLI arguments, formatted by RawTextHelpFormatter.
- check_argument_types(parser): public, module-level, returns None. Skip the "help" action and actions with a truthy const (store_true). Any other action with type None raises ValueError: "Argument '<dest>' doesn't have a type specified". Typed actions pass silently.
- parse_eval_args(parser): calls check_argument_types, then returns parser.parse_args() as argparse.Namespace.

## Module architecture
- Place check_argument_types between _int_or_none_list_arg_type and setup_parser.
- Move parser construction from parse_eval_args into setup_parser, keeping argument order.
- Add type=str to --model, --tasks, --model_args, --wandb_args; type=dict to --gen_kwargs, changing no other attribute.

## Implementation constraints
- Use only argparse type declarations: no validators, helpers, isinstance checks, imports, or other exceptions.
- Format with ruff-format, line length 88.

## Documentation
- check_argument_types docstring: Check all CLI args are typed; raise an error if not.

## Test requirements
- File tests/test_cli.py; module-level functions; no classes.
- test_cli_parse_error: typed --model, untyped --tasks; check_argument_types raises ValueError.
- test_cli_parse_no_error: --model and --tasks both typed str; check_argument_types does not raise.
