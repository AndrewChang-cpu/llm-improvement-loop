Argument typing check (lm_eval/__main__.py)

## Workflows
1. With falsy args, cli_evaluate calls setup_parser() then parse_eval_args(parser); otherwise it uses the given args.
2. parse_eval_args runs check_argument_types before parse_args().
3. Args passed into cli_evaluate are never checked.

## API contracts
- setup_parser(): no parameters; returns unparsed argparse.ArgumentParser with all CLI arguments, using RawTextHelpFormatter.
- check_argument_types(parser): public, module-level, returns None. Skip the "help" action and store_true flags (truthy const). Any other action with type None raises ValueError: Argument '<dest>' doesn't have a type specified. Raise no other exception.
- parse_eval_args(parser): calls check_argument_types, then returns parser.parse_args() as argparse.Namespace.

## Module architecture
- Place check_argument_types after _int_or_none_list_arg_type, before setup_parser.
- Move parser construction from parse_eval_args into setup_parser, keeping argument order.
- Add type=str to --model, --tasks, --model_args, --wandb_args; type=dict to --gen_kwargs. Change no other argument attributes.

## Implementation constraints
- Use argparse type declarations only: no validators, helpers, imports, isinstance checks, or new exceptions.
- Format with ruff-format, line length 88.

## Documentation
- check_argument_types docstring summary: Check to make sure all CLI args are typed, raises error if not

## Test requirements
- Add module-level tests to tests/test_cli.py.
- test_cli_parse_error: typed --model, untyped --tasks; check_argument_types raises ValueError.
- test_cli_parse_no_error: --model and --tasks both typed str; check_argument_types does not raise.
