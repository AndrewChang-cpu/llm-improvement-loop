Argument typing check for the lm-eval CLI (lm_eval/__main__.py)

## Workflows
1. cli_evaluate with falsy args: call setup_parser(), then parse_eval_args(parser); otherwise use given args unchanged.
2. parse_eval_args runs check_argument_types before parse_args().
3. The typing check never runs on args passed into cli_evaluate.

## API contracts
- setup_parser(): no parameters; returns an unparsed argparse.ArgumentParser with all CLI arguments, using RawTextHelpFormatter.
- check_argument_types(parser): public, module-level; takes an argparse.ArgumentParser; returns None. Skip actions whose dest is "help" or whose const is truthy (store_true flags). Any other action with type None raises ValueError: Argument '<dest>' doesn't have a type specified. Typed actions pass silently; raise only ValueError.
- parse_eval_args(parser): calls check_argument_types(parser), then returns parser.parse_args() as argparse.Namespace.

## Module architecture
- Place check_argument_types after _int_or_none_list_arg_type and before setup_parser.
- setup_parser holds construction moved from parse_eval_args, keeping argument order and ending with --trust_remote_code.
- Add type=str to --model, --tasks, --model_args, --wandb_args; type=dict to --gen_kwargs.
- Change no other argument attributes.

## Implementation constraints
- Use argparse type declarations only: no validators, helpers, isinstance checks, or imports; no new checks in cli_evaluate or other modules.
- Format with ruff-format, line length 88.

## Documentation
- check_argument_types docstring summary: Check to make sure all CLI args are typed, raises error if not

## Test requirements
- Put module-level functions (no classes) in tests/test_cli.py.
- test_cli_parse_error: typed --model, untyped --tasks; expects ValueError.
- test_cli_parse_no_error: --model and --tasks both typed str; expects no exception.
