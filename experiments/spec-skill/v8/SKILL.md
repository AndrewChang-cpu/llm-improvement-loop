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
- Write each bullet as a compressed fragment of at most 20 words. Facts about one name go in
  adjacent bullets of one section, never in a second section. The example in section 7 shows the
  density to aim for.

Every draft and every revision ends with the compression pass in section 4. Earlier versions of this
guide asked for short drafts but left the pass optional, and a later simplification still cut more than
half of the words in some specifications while ten of ten implementations kept passing. Nearly all of those cuts were
rewording and merging, not removed facts.

## 0. The first revision is the whole specification

Aim for ten of ten passing implementations on the first revision. In our data only 19 of 119 first
revisions did. The usual reason: the first revision fixed only what the original PR description's
implementations failed on, and the next batch then failed on things nobody had reported yet. Across
revisions before convergence, more than half of the convention failures were in the agents' own tests,
and most of the rest were in docstrings, changelog entries, and documentation pages. The final edit
before convergence most often changed Test requirements.

So on the first revision, write every section below from the reference, even where no run failed yet:

- **Test requirements**: the test file and class, each test's name and the exact expectation it
  asserts, which fixtures or helpers to use, and that tests follow the same formatter, line length,
  and lint rules as source. Say "add no other tests" when the reference adds only these.
- **Documentation**: each new docstring's sections and literal summary line, the changelog path and
  entry with every value, and each documentation index entry with its position.
- **Implementation constraints**: the formatter and linters with their configured values, and import
  order.

Keep each of these short (section 4). Completeness here is what avoids a second revision.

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

## 4. Compressed form and the compression pass

After refinement, a separate simplification pass shortened converged specifications while ten of ten
implementations still passed. Its cuts kept every name, value, path, message, and prohibition, and
removed only words around them. Write that form directly.

### Compressed form

1. **One home per name.** All facts about a class, function, or option (base class, parameters,
   defaults, return value, errors, and what it must not do) go in adjacent API contracts bullets of at
   most 20 words each. Do not restate them in Implementation constraints, Workflows, or Test
   requirements.
2. **Fragments, not sentences.** Drop articles, "the existing", "the agent must", "make sure", and
   "in that order" when the list already shows the order. Write
   "`load(path, strict=False)` -> `Config`; raises `KeyError` on missing section; no caching." rather
   than a paragraph about it.
3. **Say each prohibition once.** If a contract says "one callable", do not also forbid the list form
   in another section.
4. **One position anchor per insertion.** "After X", not "after X and before Y, at the end of the file".
5. **No explanation.** Drop reasons and consequences: "so the star import exports it", "as its
   neighbors do", "for consistency", "since the module already". If the reason implies a rule, write
   only the rule ("add no `__all__` entry"). Delete every clause that starts with "so", "because",
   "since", "which means", or "to ensure", and every parenthetical or "such as" / "e.g." example that
   gives no literal value the agent needs.
6. **Point to a neighbor for copied formats.** "Docs entry after X, same format as its neighbors"
   replaces a description of the heading, underline, and directive.
7. **Tests: file, class, test names, and the check.** No imports, setup, or helpers the agent can read
   from existing tests.
8. **Leave out unchanged things.** No "edit no other files", "no edit to X", or "X is already
   imported", unless agents in the feedback actually changed X.

### Compression pass

Run these steps on the whole specification before returning it, on the first draft and on every
revision:

1. Keep only the headings API contracts, Implementation constraints, Module architecture,
   Documentation, and Test requirements, plus Data model or Workflows if they hold a fact no other
   section states. Move each fact from any other section (Dependencies, Compatibility, Naming,
   Validation, Error handling, acceptance criteria) into one of these, unless it is already stated
   there, and delete that section.
2. Merge bullets that describe the same name, file, or rule into one.
3. Delete each bullet or clause that another bullet already states or implies, and each clause the
   no-explanation rule above removes.
4. Rewrite every remaining bullet in about two thirds of its words, at most 20 words. Keep every
   literal name, value, message, path, convention value, and prohibition; remove only the words
   around them.
5. Compare with the draft. A first draft usually loses about a third of its words; if it lost less
   than a fifth, repeat steps 2 to 4.

Rewording and merging is not removing a constraint. The pass must never drop a literal value, an
environment fact, an exclusion, or a fix made for a reported failure.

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
repeated or unchanged-file sentence is not removing a constraint. Then run the compression pass over
the whole specification, so revisions do not accumulate wordy fixes.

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

- [ ] Each public name has exactly one bullet, and the compression pass in section 4 has been run.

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
