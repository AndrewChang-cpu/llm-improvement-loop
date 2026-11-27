---
name: feature-spec-writing
description: Write or revise a specification that a coding agent will implement as a feature addition to an existing repository, so that implementations follow the repository's design. Derived from refining specifications for 120 FEA-Bench features until ten of ten independent implementations passed behavioral and structural review.
---

# Writing feature specifications for coding agents

A coding agent given a PR description usually implements *a* version of the feature, not *the* version
the repository needs. In our experiments, 102 of 120 original PR descriptions produced no acceptable
implementation out of ten. After refinement, 112 converged. The content that made the difference is
consistent across repositories, and this guide describes it.

The agent reading your specification sees only the specification and the original repository. It does
not see the merged implementation, the PR discussion, or other agents' attempts. Anything it needs that
cannot be read from the repository must be in the specification.

It does not need anything it can read from the repository. After refinement, a separate pass cut a
median 27% of each converged specification and ten of ten implementations still passed. Write the
short version the first time. These lines were cut in almost every case, so never write them:

- a fact already stated in another section, such as acceptance criteria or workflow steps that
  repeat the API contracts
- a file, import, or class that needs no change ("no edit to X", "X is already imported", "edit no
  other files")
- the format of an entry the agent can copy from the entry next to it, such as a documentation index
  entry, alias line, or license header: write "in the same format as its neighbors" instead
- a second position anchor ("after X and before Y"): give one
- a list of forbidden helpers or checks where one phrase covers them ("add no extra validation")
- reasons, consequences, and notes such as "for verification"
- test imports and setup the agent can read from existing tests

Two limits keep a draft short:

- Use only these headings: API contracts, Implementation constraints, Module architecture,
  Documentation, Test requirements. Add Data model, Workflows, or another heading only for a
  requirement none of these can hold. Do not write Goals, Scope, Terminology, or acceptance criteria.
- Write each bullet as one sentence of at most 25 words. Split a longer rule into separate facts or
  cut it. The example in section 7 shows the density to aim for.

Before returning the specification, read every sentence once more and delete it if it matches a line
above. Section 4 gives more detail.

## 1. Investigate before writing

Do these before writing a single requirement. Most failures in our data came from facts the
specification could have stated but did not.

1. **Find the closest existing analogue** of the feature (a sibling class, transform, command, column,
   rule) and the mechanism it uses: base class, registry, dispatch table, factory, hook, or decorator.
   The single most common architectural failure was building a parallel mechanism next to an existing
   one.
2. **Find every place the feature must be registered or exported**: `__all__` lists, package
   `__init__` re-export lines, registries, theme or style tables, documentation indexes, test
   exemption lists, enum members, type unions, renderer dispatch.
3. **Find the exact public names, signatures, defaults, return values, and error types** the feature
   must have. If a reference implementation is available, take them from it, not from the PR text.
4. **Check the PR text against the code.** PR titles and descriptions often propose names or designs
   that were changed before merge (for example a function proposed as `build_grid` merged as
   `subplot_mosaic`, or a method titled `default_columns` merged as `get_default_columns`). Agents
   follow the PR text faithfully and then fail. Treat every name and design in the PR as unverified.
5. **Check whether the PR bundles more than its title says.** If the merged change also adds a helper,
   a second class, or a refactor that tests depend on, the specification must list it.
6. **Find the enforced conventions and their values**: formatter and line length, import ordering,
   type checker settings, license headers, docstring style, minimum Python and library versions.
7. **Find the changelog convention**: the exact file or fragment directory, entry format, section, and
   the concrete values an entry needs (PR number, contributor name and handle, version).
8. **Find environment facts an agent is likely to get wrong**: attributes or methods that do not
   exist, aliases missing from the pinned library version, which module defines a name, objects whose
   values are read-only, how a test fixture or mock clock actually behaves.
9. **Find the test layout**: which test module and class new tests belong in, shared fixtures and
   helpers, and which existing tests touch the code being changed.

## 2. Sections to include

Use these headings. They are the ones that carried the feature in our data; after refinement,
simplification removed them from at most 11% of the specifications that had them.

| Section | What it must contain |
|---|---|
| **API contracts** | Every public name the feature adds or changes, with exact parameter names and order, defaults, accepted types, return value, raised error types, and exact message text when callers or tests match it. Never removed in 98 simplified specifications. |
| **Implementation constraints** | The existing helper or mechanism to use, the alternative the agent must not build, existing values and behavior that must not change, enforced conventions with their values. |
| **Module architecture** | The file each piece belongs in, and every registration or export point from step 1.2. |
| **Workflows** | Only ordering, timing, and edge cases that API contracts do not already state: empty, missing, zero, None, duplicate, and when each check happens. Leave it out when every step would repeat a contract. |
| **Data model** | Only if the feature adds or changes data structures, enum members, constants, or formats. Give literal values. |
| **Test requirements** | The test module and class, exact test names if they matter, what each test must cover, which existing tests must not be changed, and any facts needed to write correct expectations. |
| **Documentation** | Docstring requirements, the exact changelog path and entry content, and documentation index entries. |

Do not write **Goals** or **Behavioral acceptance criteria**; a title line says what the feature is,
and every check belongs in the section that states the fact.

### Sections to include only when the feature touches them

Simplification removed these from 22–46% of the specifications that had them. Include one only when
the feature actually has a requirement of that kind, and then state the requirement concretely.

- **Dependencies**: only if the feature adds, forbids, or guards an import. The surrounding code
  usually already shows the import direction, and dependency criteria almost never failed.
- **Naming, Validation, Error handling**: only for rules not already stated in API contracts.
- **Compatibility**: only for a concrete constraint, such as the oldest supported Python or library
  version and the construct it rules out.
- **Logging, Reliability, Maintainability, Performance, Security**: only for a concrete, checkable
  requirement.

### Content to leave out

These were removed safely in almost every accepted simplification:

- restated goals and motivation
- in-scope and out-of-scope lists that other sections already cover
- terminology definitions and assumptions that restate the repository
- rationale attached to rules
- workflow steps that repeat the API contracts
- PR template text such as checklists, issue links, and "fixes #123"

Do keep an explicit exclusion when the reference changes something you do not want implemented, or
when a reviewer would otherwise expect it. Those lines protected implementations from being failed for
leaving it out.

## 3. Writing rules

Each rule comes from a pattern that recurred across repositories.

1. **Write literals, not descriptions.** Give the identifier, not a phrase that describes it. A
   specification that said "the linear operator" produced a parameter named `linear_operator` in ten
   of ten implementations; the reference uses `linear_op`. Rewriting exact output formats as prose
   brought back failures they had fixed. Names, defaults, keys, format strings, sentinel values, URL
   roots, and error messages should all appear literally.
2. **Name the mechanism to use, and the alternative to avoid.** "Use the existing X; do not add Y" is
   the edit most often followed by a jump to ten passing implementations. Say which existing helper
   performs a step, and forbid the obvious hand-written replacement.
3. **Give every value the agent cannot look up.** Agents cannot know a PR number, a contributor's name
   or handle, or a release version. Asking them to "follow the format of neighboring entries" or to
   use a placeholder produced placeholder text in up to nine of ten implementations. Supply the value,
   and forbid placeholders. Never tell the agent to look something up in information it does not
   have.
4. **State the environment facts.** A single sentence such as "the collector has no `stats`
   attribute" or "this unit lives in the astrophysical units module, not the SI module" repeatedly
   fixed failures that no amount of behavioral description fixed.
5. **Enumerate everything the change includes.** List every class, helper, export, and file the
   feature adds or modifies, including bundled extras the PR title does not mention.
6. **Describe states, not intentions.** Abstract verbs are read literally in unexpected ways. "Function
   handling turned off" made agents clear a list that had to be kept; "propagates unchanged" made
   agents write identity assertions; "each commented" made agents comment out test rows. Say exactly
   what value or state results, for example "keep the incoming function list".
7. **Verify every statement against the code.** A wrong statement is followed more reliably than a
   missing one is guessed. A specification that required a header "then a period" failed ten of ten
   implementations until the period was removed. "The import already exists" led agents to omit it.
   Hygiene rules such as "do not keep values no caller reads" led agents to delete public API.
8. **Keep process notes out of the specification.** Notes about the reference, conflicts, or review
   ("matches the reference", "this test name is misleading") were copied into docstrings, comments,
   and test names.
9. **Prefer intended behavior over copied defects.** If the reference has a quirk the feature must
   reproduce, state the observable behavior and say that it is intended. Do not describe it in terms
   that invite a "fix" or an invented API.
10. **State conventions with their values.** "Black, line length 88", "isort profile black", "a blank
    line before the class", "120 columns". Without values, each convention was fixed one failure at a
    time over several revisions.
11. **Constrain the tests the agent writes.** Late failures were mostly in agents' own tests. Say where
    tests go, which existing tests must not be edited or deleted, how fixtures and mocks behave, and
    which exact expectations to assert. Do not ask agents to hand-derive complex golden output.
12. **Keep scope tight.** Adding behavior the feature does not need, or rewriting the whole
    specification at once, preceded several large drops.

## 4. Say each fact once, in the fewest words

After refinement, a separate pass removed a median 27% of each converged specification while ten of
ten implementations still passed. The cuts were spread across every section, about a quarter of the
words in each, so they came from how sentences were written, not from whole sections. Write the short
version the first time:

1. **Give each fact one home.** A name, default, error, or check appears in one section. Do not
   repeat API contracts as workflow steps, acceptance criteria, consequences, or a second phrasing
   elsewhere.
2. **State only what changes.** Leave out files that need no edit, "edit no other files", imports that
   already exist, and "as in sibling classes" when nothing differs from the siblings. Keep a "do not
   change" line only for something an agent is likely to change.
3. **Point to a neighbor for formats the repository already shows.** For an entry copied from an
   adjacent one, such as a documentation index entry, an alias line, or a registry row, write "in the
   same format as its neighbors" and give only the position. Spell out formats only for new output
   the agent cannot copy.
4. **Give one position anchor.** "After X" is enough; do not add "and before Y" or "at the end of the
   file" too.
5. **Forbid the likely alternative in one phrase.** "Add no helpers or validation for the argument" covers
   a list of specific helpers, checks, and error types.
6. **Drop words another word already implies.** "Required" already means no default. A subclass
   already calls its base. "Exactly" is needed only before a literal string.
7. **Instruct, do not explain.** Leave out reasons, consequences, worked derivations, and notes such
   as "for verification".
8. **Give a test its name and its check only.** Imports and setup the agent can read from the existing
   tests or the API contracts do not need restating.

Keep everything that rules 1 to 11 of section 3 require: literal names, values the agent cannot look
up, environment facts, conventions with values, and exclusions an agent or reviewer would otherwise
get wrong. Shorter wording of these is fine; removing them is not.

## 5. Revising after failed implementations

When you revise a specification because implementations failed review, match the fix to the failure.

| Failure reported | Fix that worked |
|---|---|
| Missing or misnamed public name, wrong parameter or default | State the exact name, parameter, and default in API contracts. |
| Different output, return value, or error | State the literal output, type, and error class and message. |
| Parallel mechanism instead of the existing one | Name the existing mechanism; forbid the alternative. |
| Missing registration or export | List the exact registration point and the line or table it goes in. |
| Wrong file or layer | Give the file path; say which module must not be edited. |
| Edge case wrong | Add the condition and its exact result to Workflows. |
| Formatting or lint | State the convention and its value. |
| Changelog or attribution | Give the exact path and the literal values; forbid placeholders. |
| Agent's own tests wrong | State the test location, the environment fact behind the wrong expectation, and the expectation to assert. |
| Attribute or import that does not exist | State the environment fact. |
| The same instruction keeps changing back and forth | Stop and verify the claim against the code before editing it again. |

Change the facts that caused the failure. Do not rewrite sections that implementations already
satisfy, and do not remove a correct constraint just because the current implementations satisfy it.
Put each fix where that fact already lives instead of adding a second copy elsewhere. Removing a
repeated or unchanged-file sentence is not removing a constraint.

## 6. Checklist

Before handing the specification to an agent, check every item:

- [ ] Every public name, parameter, default, return value, error type, and matched message appears literally.
- [ ] Each step that has an existing mechanism names it, and the obvious alternative is forbidden.
- [ ] Every file to change and every registration or export point is listed.
- [ ] Every name and design taken from the PR text was checked against the code.
- [ ] Anything bundled with the change beyond its title is listed.
- [ ] Changelog path and every value the agent cannot know are given; placeholders are forbidden.
- [ ] Environment facts the agent could get wrong are stated.
- [ ] Enforced conventions are stated with their values.
- [ ] Test location, constraints on existing tests, and needed fixture facts are stated.
- [ ] No sentence describes an intention where it could state a value or state.
- [ ] No process notes, rationale, restated goals, or PR boilerplate remain.
- [ ] No actual code: describe contracts in prose, tables, or labeled pseudocode.
- [ ] No fact appears twice, and no line describes a file, import, or format that does not change.

Then make one cutting pass. For each sentence, delete it if another sentence already says it, if it
describes something unchanged, or if it explains instead of instructing. Shorten the rest. A first
draft usually loses about a quarter of its words this way without losing any requirement.

## 7. Examples

### A complete specification that worked

Rich-2200 adds a method to set the terminal window title. Its PR description had 207 words, mostly
checklist, and no implementation passed. After refinement and simplification, this 272-word
specification produced ten of ten passing implementations. Note that every line states a name, a
location, a literal value, a constraint, or a test, and that nothing restates the goal.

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

### Before and after

The "before" lines are quoted from specifications that failed; the "after" lines paraphrase the
revisions that fixed them.

**A described name versus a literal one.**
Before: "The solver takes the linear operator and the number of iterations."
After: "Constructor parameters are named exactly linear_op and num_iter, in that order."
The first produced `linear_operator` in every implementation.

**A value the agent cannot know.**
Before: "Add a changelog entry crediting the contributor in the same form as neighboring entries."
After: "Add the entry for pull request 26506, crediting Adrin Jalali. Do not use
placeholder text."
The first produced placeholder authors in most implementations; the second converged.

**No mechanism versus a named one.**
Before: "Map the compiler version to the matching toolset."
After: "Use the existing MSVC predicate to detect the compiler. Do not add a compiler-version-to-toolset
table or call the vcvars argument helper."
The second took the feature from zero to ten passing implementations.

**A wrong claim versus a verified one.**
Before: "The fallback header is the section name, then a period."
After: "The fallback header is the section name with no trailing punctuation."
The reference has no period; the first version failed every implementation.

**An abstract verb versus a concrete state.**
Before: "Template processing runs with function handling turned off."
After: "Template processing keeps the incoming function list and skips only the resolution step."
The first made seven of ten implementations clear the function list.
