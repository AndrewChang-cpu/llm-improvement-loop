Proposed approach for testing CLI arg parsing

See discussion here: https://github.com/EleutherAI/lm-evaluation-harness/issues/1518

Here's an approach to start testing CLI argument parsing:

1. Separate out setting up the argument parser in `parse_eval_args` into a separate method, `setup_parser` that gets called in `parse_eval_args`
2. Create unit tests that call the parser for each of the command line arguments 
3. Adding specific TypeError exceptions at each argument entrypoint in the `cli_evaluate` method

Let me know what you think about this approach. If it seems reasonable, I'll add the tests for the rest of the methods and exceptions where it's reasonable.  

@LSinev @haileyschoelkopf 
