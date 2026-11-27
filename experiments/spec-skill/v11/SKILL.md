---
name: feature-spec-writing
description: Write or revise a specification that a coding agent will implement as a feature addition to an existing repository, so that the implementation matches the intended change and follows the repository's design. Use when writing a feature spec from scratch or revising one after implementations failed review.
---

# Writing feature specifications for coding agents

A coding agent given a short feature request usually implements *a* version of the feature, not *the*
version the repository needs. A good specification closes that gap.

The agent sees only the specification and the repository. It does not see the intended
implementation, the discussion behind it, or earlier attempts. So the specification has two jobs:

- **Complete**: state everything the agent cannot read from the repository.
- **Minimal**: state nothing else. Every extra sentence is one more thing to misread, and a long
  specification hides the few lines that matter.

Sections 1 to 3 make a specification complete; section 4 makes it minimal. Do both on every draft and
every revision.

## 1. Investigate before writing

Most failures come from facts the specification could have stated but did not. Find:

1. **The closest existing analogue** (a sibling class, transform, command, column, rule) and the
   mechanism it uses: base class, registry, dispatch table, factory, hook, or decorator. Without it,
   agents build a parallel mechanism next to the existing one.
2. **Every registration or export point**: `__all__` lists, package `__init__` re-exports, registries,
   style tables, documentation indexes, test exemption lists, enum members, type unions, dispatch.
3. **The exact public names, signatures, defaults, return values, and error types** of the intended
   change. If a reference implementation exists, take them from it.
4. **Where the request text is wrong.** Names and designs in a feature request or PR often change
   before merge. Agents follow the text faithfully, so treat it as unverified.
5. **Anything bundled beyond the title**: a helper, second class, or refactor that tests depend on.
6. **Enforced conventions and their values**: formatter and line length, import order, type checker,
   license header, docstring style, minimum Python and library versions.
7. **The changelog convention**: file or fragment directory, entry format, and the values an entry
   needs (PR number, contributor name and handle, version).
8. **Environment facts an agent is likely to get wrong**: attributes that do not exist, aliases missing
   from the pinned version, which module defines a name, how a fixture or mock actually behaves.
9. **The test layout**: test module and class, shared fixtures and helpers, existing tests that touch
   the changed code.

## 2. What to write

Use these headings:

| Section | Contents |
|---|---|
| **API contracts** | Every public name added or changed: parameters in order, defaults, types, return value, error types, and exact messages that callers or tests match. |
| **Implementation constraints** | The existing mechanism to use and the alternative to avoid; behavior that must not change; enforced conventions with their values. |
| **Module architecture** | The file each piece belongs in, with one position anchor, and every registration or export point. |
| **Documentation** | Docstring summary lines and sections, the changelog path and literal entry, documentation index entries. |
| **Test requirements** | Test file and class, each test's name and the expectation it asserts, fixtures to use, existing tests that must not change. |

Add **Data model** only for new data structures, enum members, constants, or formats, with literal
values, and **Workflows** only for ordering and edge cases (empty, None, duplicate, when a check runs)
that no contract states. Do not write Goals, Scope, Terminology, Assumptions, acceptance criteria, or
separate Dependencies, Compatibility, Naming, Validation, or Error handling sections; put each such
fact under the heading above where it belongs.

Three things fail late, after everything else is fixed, so state them in the first draft whenever the
intended change contains them, one line each with literal values:

- each test the change adds: file, name, and the expectation it asserts;
- the formatter or linter that runs over the changed files, including tests, with its value;
- the changelog entry: path and literal text, with every value the agent cannot know.

Add nothing else that no failure calls for.

## 3. Writing rules

1. **Write literals, not descriptions.** Give `linear_op`, not "the linear operator"; agents invent a
   name from the description. Names, defaults, keys, format strings, sentinels, and messages appear
   literally.
2. **Name the mechanism and forbid the alternative**: "use the existing X; do not add Y".
3. **Give every value the agent cannot look up**: PR number, contributor name and handle, release
   version. Forbid placeholders; "follow the neighboring entries" produces placeholder text.
4. **State environment facts**, such as "the collector has no `stats` attribute". One such line
   prevents failures no behavioral description prevents.
5. **Describe states, not intentions.** "Function handling turned off" can mean clearing a list that
   must be kept; write the resulting state: "keep the incoming function list".
6. **Verify every statement against the code.** Agents follow a wrong statement more reliably than
   they guess a missing one.
7. **Keep process notes out.** Notes such as "matches the reference" end up in docstrings, comments,
   and test names.
8. **Justify intended quirks.** If the intended behavior looks like a defect or a regression, state
   it, say it is intended, and give the one fact that makes it correct. A bare "intended" does not
   stop agents from "fixing" it or reviewers from failing correct implementations.
9. **Keep exclusions an agent or reviewer would otherwise get wrong**, such as something a reviewer
   would expect but the change leaves out.
10. **No code.** Describe contracts in prose, tables, or labeled pseudocode.

## 4. Write it minimal

Write every bullet this way:

- **Fragments of at most 20 words**, not sentences. Drop articles, "the existing", "the agent must",
  "make sure". Write "`load(path, strict=False)` -> `Config`; raises `KeyError` on missing section;
  no caching."
- **One home per fact.** All facts about one name go in adjacent bullets of one section. State each
  prohibition and each named mechanism once.
- **No explanations.** Cut reasons and consequences ("so the star import exports it", "for
  consistency"), evidence ("as setup.cfg selects"), and examples or parentheticals that carry no
  literal value. If a reason implies a rule, write only the rule. The fact that justifies an intended quirk
  (rule 8) is the one exception.
- **Nothing unchanged.** No "edit no other files", "no edit to X", or "X is already imported", unless
  agents actually changed X.
- **Point to neighbors for copied formats**: "after X, same format as its neighbors" replaces a
  description of an index entry, alias line, or license header. One position anchor per insertion.
- **Tests: file, class, names, and checks only.** No imports or setup the agent can read from
  existing tests.

Then run this pass over the whole specification, on the first draft and on every revision:

1. Move facts out of any heading not listed in section 2 and delete the heading.
2. Merge bullets about the same name, file, or rule.
3. Delete any bullet or clause that another bullet already states or implies, or that the rules above
   cut.
4. Rewrite each remaining bullet in about two thirds of its words. Keep every literal name, value,
   message, path, convention value, prohibition, and fix for a reported failure.
5. If the pass removed little, repeat steps 2 to 4; a first draft usually loses about a third.

## 5. Revising after failed implementations

Match the fix to the failure:

| Failure reported | Fix |
|---|---|
| Missing or misnamed name, wrong parameter or default | State the exact name, parameter, and default in API contracts. |
| Different output, return value, or error | State the literal output, type, error class, and message. |
| Parallel mechanism | Name the existing mechanism; forbid the alternative. |
| Missing registration or export | Give the exact registration point. |
| Wrong file or layer | Give the file path; say which module must not be edited. |
| Edge case wrong | Add the condition and its exact result. |
| Formatting or lint | State the convention and its value. |
| Changelog or attribution | Give the path and literal values; forbid placeholders. |
| Agent's own tests wrong | State the fact behind the wrong expectation and the expectation to assert. |
| Attribute or import that does not exist | State the environment fact. |
| An instruction keeps flipping | Verify the claim against the code before editing it again. |

Change only the facts that caused the failure, where that fact already lives. Do not remove a correct
constraint because current implementations satisfy it. Then run the section 4 pass, so fixes do not
accumulate words.

## 6. Checklist

- [ ] Every public name, parameter, default, return value, error type, and matched message is literal.
- [ ] Each existing mechanism is named and the obvious alternative forbidden.
- [ ] Every file to change and every registration or export point is listed.
- [ ] Names and designs from the request text were checked against the code; bundled extras are listed.
- [ ] Every value the agent cannot know is given; placeholders are forbidden.
- [ ] Environment facts and conventions, with values, are stated.
- [ ] No heading outside section 2, no fact stated twice, no explanation, no unchanged-file line.
- [ ] The section 4 pass has been run on this draft.

## 7. Example

A specification for a method that sets the terminal window title. Every line states a name, a
location, a literal value, a constraint, or a test; nothing restates the goal.

    Terminal window title setting

    ## Workflows
    1. Console buffers a title control only when show_cursor passes, returning its result.
    2. Legacy Windows flush calls set-title once per title control, in order.
    3. Other paths emit the sequence as text; control segments drop when not a terminal.

    ## Data model
    - Append SET_WINDOW_TITLE to the control type enum without renumbering.
    - A title control pairs SET_WINDOW_TITLE with title text and joins the union.
    - Title sequence: ESC, right bracket, zero, semicolon, title text, BEL (0x07).

    ## API contracts
    - Console set_window_title(title): returns true when the control was written, false when not a
      terminal; never raises. True does not mean the title changed. Sits beside show_cursor; no
      Windows calls.
    - Control title(title): returns an unstyled Control whose text is the title sequence, carrying
      one title control.
    - Legacy renderer: passes the control's second item as the set-title argument.

    ## Implementation constraints
    - Follow the existing parameterized-control if/elif pattern; add no imports.
    - Register the type in the formatting table, enum, union, and renderer dispatch.
    - Change no existing values or output; write title text unmodified; catch no wrapper exceptions.
    - Format with Black at 88 characters.

    ## Documentation
    - Console docstring: Rich cannot restore titles; true means only the control was written.
    - Control docstring: summary and title Args entry.
    - CHANGELOG: Unreleased Added bullet linking pull request 2200.

    ## Test requirements
    - Console test (forced terminal, skipped on legacy Windows): set_window_title("hello") writes the
      sequence, returns true.
    - Control test: Control.title("hello") yields the unstyled sequence and a title control holding
      "hello".
    - Renderer test (Windows only): mocked wrapper; set-title called once with "Hello, world!".
