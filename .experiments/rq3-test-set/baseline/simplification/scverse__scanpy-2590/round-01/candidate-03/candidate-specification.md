# Aggregation via group-by in `sc.get`

## Goals
- Provide a public function `aggregate`, exported from the `scanpy.get` package, that computes grouped summaries of an AnnData matrix (for pseudobulking and plotting) and returns a new AnnData with one row per group.
- Provide the same aggregation for an in-memory matrix (dense array or any scipy sparse type), returning one array per requested aggregation.
- Support four aggregations, individually or together: `sum`, `mean`, `var` (sample variance by default), and `count_nonzero`.
- Let callers choose the source matrix (X, a layer, an obsm entry, or a varm entry), the grouping axis, an optional mask, and the variance degrees of freedom.

## Scope
In scope: AnnData input and dense or any scipy sparse input (csr, csc, coo, lil, dok, and others), on both axes; grouping by one or several columns of the grouping-axis annotation table; source selection with at most one of `layer`, `obsm`, `varm`; masking; `dof`; the documentation changes under Module architecture.

Out of scope (do not implement): weighted aggregation; keeping group combinations absent from the data; passing a pandas Series as the grouping key; aggregations beyond the four (min, max, std, nan-aware variants, nonzero means); Dask or out-of-core execution; renaming `count_nonzero`.

## Assumptions
- Groups are the combinations of grouping-column values that occur in the data.
- The existing mask helper in `scanpy/get/get.py` and the utilities module `scanpy/_utils/__init__.py` are reused, not reimplemented.
- Only numpy, pandas, anndata, and scipy.sparse are used, all already used by scanpy.

## Terminology
- **Grouping axis**: the axis whose annotation table holds the grouping columns (axis 0 = `obs`, axis 1 = `var`). The aggregated matrix has one row per group along it.
- **Feature axis**: the other axis; its annotation table is carried into the output.
- **Axis value**: 0 or `obs` selects axis 0; 1 or `var` selects axis 1. If the axis is not given, it is 1 when `varm` is truthy (a provided, non-empty key) and 0 otherwise. Truthiness is used only for this default; source checks use **Source given**.
- **Source given**: a `layer`, `obsm`, or `varm` argument is given when its value is not None. An empty string is a given value, looked up as a key; a missing key fails rather than being ignored.
- **Aggregation name**: one of `count_nonzero`, `mean`, `sum`, `var`.
- **Group label**: the grouping-column values for one group, each as text in the form pandas holds it in that column's categories, joined with underscores in grouping-column order. Datetime values use pandas timestamp text (for example `2020-01-01 00:00:00`), not numpy datetime64 text.
- **Mask semantics**: a mask entry of True keeps its row; False marks the row masked out. Polarity is never inverted, as with the repository's other `mask_var`-style parameters.
- **Masked-out row**: a row along the grouping axis whose mask entry is False. It contributes zero to sums and counts but still counts toward its group's size.

## Workflows
Dispatch (every call): the public `aggregate` dispatches on the type of its first positional argument. An AnnData argument runs the AnnData path; a dense array or scipy sparse matrix runs the matrix path. The public function does no type check of its own and converts no other argument types.

AnnData path, in order:
1. Resolve the axis: apply the default from Terminology if not given. Reject any value other than 0, 1, `obs`, or `var`.
2. If a mask is given, validate it with the existing mask helper against the grouping axis. A string names a boolean column of that axis's annotation table; an array must be boolean with length equal to the grouping axis.
3. If more than one of `layer`, `obsm`, `varm` is given, raise TypeError.
4. Select the source so its rows are the grouping-axis items:
   - `varm` given: require axis 1; use the varm entry without transposition.
   - `obsm` given: require axis 0; use the obsm entry as-is.
   - `layer` given: use the layer, transposed if axis is 1.
   - Otherwise use X, transposed if axis is 1.
5. Build group labels. Convert each grouping column to a categorical with unused categories removed. Candidate groups are the cross product of categories, with the first named column varying slowest; keep only combinations that occur. Store one combined categorical per row, with the observed labels as its categories in group order, plus the group-label table.
6. Apply the public `aggregate` to the source matrix with `by` set to the combined categorical, passing `func`, `mask`, and `dof` through. Reach the matrix implementation only through this dispatch, never by calling it by name, so types registered on the public `aggregate` are honored.
7. Build the result AnnData: one layer per aggregation name, no X. For axis 0, groups are rows and the source var table is the var table. For axis 1, the result is transposed: the source obs table is its obs and groups are its var.

Matrix path (`by` is a categorical with one entry per row; no axis):
- Build a membership matrix with one row per category and one column per input row. An entry is 1 when the row belongs to the category and is kept by the mask (or no mask is given), and 0 when the row is masked out. Masked-out rows still count toward category size.
- Normalize `func` to a set of names once, here; duplicates collapse. Reject names outside the allowed set.
- `sum`: membership product with the data, as a dense result.
- `count_nonzero`: membership product with the nonzero pattern of the data.
- `mean`: sum divided by n, where n is the total row count per category including masked-out rows.
- `var`: convert the membership-weighted sum of data and of squared data to dense arrays first (squaring sparse data with the sparse element-wise power operation). Divide both by n to get the mean and the mean of squares; var is the mean of squares minus the mean squared. Apply the precision rule to this dense result. Then, if `dof` is not zero, multiply by n / (n - `dof`) as a dense operation.
- If both `mean` and `var` are requested, compute the mean once and reuse it.
- Categories with no rows are not filtered on this path.

Pseudocode (describes the arithmetic; not code to copy):
```
for each group g:
    n = rows in g, including masked-out rows
    mean = (sum of kept values) / n
    mean_sq = (sum of squared kept values) / n
    var = mean_sq - mean * mean
    precision = 2^43 if source dtype is float64 else 2^21
    if precision * var < mean * mean: var = 0
    if dof != 0: var = var * n / (n - dof)   # see Reliability when n == dof
```

A group whose rows are all masked out is still reported, with zero sums, counts, mean, and variance, unless its size equals `dof` (see Reliability).

## Data model
- Group-label table: the index is the group label, in group order, matching the result rows. One column per grouping column, each a categorical whose categories are the observed values (unused ones removed) in the source column's category order. A user-ordered categorical keeps its user order; a non-categorical column uses its sorted order. Do not re-sort categories by value.
- Combined categorical (matrix path input): its categories are the observed group labels in group order.
- Aggregation layers: keyed by aggregation name, one per requested name. Each is a numeric array with groups as rows and features as columns, before any axis-1 transposition. `count_nonzero` may stay sparse for sparse sources; `sum`, `mean`, and `var` are dense. Dtypes follow the membership-weight rule under Implementation constraints.
- The AnnData result has no X.
- Feature annotations come from the source with their names: for axis 0 (including obsm input), the source var table; for axis 1 (including varm input), the source obs table. Do not generate synthetic feature names.
- The source AnnData is not modified.

## API contracts
- Public name `aggregate`, exported from `scanpy.get`; it is the dispatch point described under Workflows.
- First positional parameter: for the AnnData form, named `adata` and annotated as AnnData; it must be passed positionally. Matrix implementations name it `data`. Passing the first argument by keyword is not part of the contract.
- `by`: a name or collection of names of grouping columns (AnnData input); a categorical with one entry per row (matrix input). `by` and `func` are positional-or-keyword.
- `func`: one aggregation name or a collection of names.
- Keyword-only parameters:
  - `axis`: unset (default), 0, 1, `obs`, or `var`. Matrix input does not take it.
  - `mask`: unset, a boolean array, or a string naming a boolean column of the grouping-axis table (strings for AnnData input only). True keeps a row; False masks it out. Polarity is never inverted.
  - `dof`: non-negative integer, default 1.
  - `layer`, `obsm`, `varm`: optional string keys. Unset (None) means not given; any other value, including an empty string, is a key that is looked up. Matrix input does not take them.
- No other parameters, such as a dtype option.
- Return: an AnnData for AnnData input; a mapping from aggregation name to array for matrix input.

## Module architecture
- Implementation in a new private module `scanpy/get/_aggregated.py`. The package initializer imports `aggregate` alongside the existing get functions and lists it in its public exports, inserted at its sorted position (after the underscore-prefixed names, before `obs_df`), not appended or placed first.
- The public `aggregate` is itself the single-dispatch function. Its default (unregistered) implementation is the AnnData implementation. The matrix implementation is registered on the public function for the dense array type and the scipy sparse base type, so all sparse subtypes are covered. The registration interface is reachable through the public `aggregate` name.
- Do not create a second private dispatcher, a type check inside the public function, or an argument-rewriting wrapper.
- The AnnData implementation reaches the matrix path by re-entering the public `aggregate` (Workflows, step 6); a direct call would bypass the registry.
- The module contains: the AnnData implementation; the matrix implementation; a helper object that holds the membership matrix and computes the moments; a helper that builds the membership matrix from codes and optional mask weights; `_combine_categories`, which combines grouping columns into one categorical and label table.
- `_resolve_axis` lives in `scanpy/_utils/__init__.py`, appended at the end as a plain function after the last existing definition. Do not place it under an unrelated section banner or add a new banner.
- Mask validation reuses the helper in `scanpy/get/get.py`.
- Dependency direction: the new module imports from `scanpy._utils` and the get module; the initializer imports the new module; nothing imports upward. Non-test modules never import test packages or test helpers (including anndata's test submodules and `scanpy.testing`).
- The complete set of changed files: the new implementation module; the new test module; the utilities module (axis helper appended); the package initializer (import and export); the get API documentation page (lists `aggregate`); and the 1.10.0 release-notes file (one Features bullet). No other files change.

## Implementation constraints
- Sparse sources stay sparse through membership products only. Convert products to dense before any subtraction, precision comparison, or dof scaling in the variance path. Never apply dof scaling to a sparse array, since implicit zeros would not become NaN.
- Element-wise power of sparse data uses the sparse power operation; the `**` operator is unsupported for sparse matrices.
- No Python loops over groups or rows; aggregation is a sparse membership product.
- Transpose before aggregation (axis 1 on X or a layer, not varm), and transpose the result for AnnData output with axis 1.
- The variance precision constant depends on source dtype (float64 versus other).
- Membership weight dtype: with a mask, the boolean mask becomes 32-bit floats; without a mask, weights are 64-bit floats equal to one. `sum` and `count_nonzero` dtypes follow from ordinary product promotion with the data: masked float32 gives float32 sums, unmasked float32 gives float64 sums. The mean divides by integer sizes and is 64-bit float.
- Every imported name must be used in its module, including annotation-only names that the final signatures no longer use. The lint configuration enforces unused-import checks.
- Only names used solely in annotations (collection and iterable types, NDArray) go in the `TYPE_CHECKING` block. The aggregation-name Literal alias and the array-union alias are runtime module-level aliases, not under `TYPE_CHECKING`, because the allowed-name check derives its set from the aggregation-name alias at runtime.
- No new third-party dependencies and no packaging changes.

## Dependencies
- numpy, pandas (categoricals), anndata, scipy.sparse. No new packages.
- Use anndata through its public `utils` submodule; the dense conversion is its `asarray` function. Do not import anndata test helpers (for example its `tests` package) in runtime code.

## Naming
- The implementation module is private: `_aggregated`. Helpers: `_resolve_axis` in `scanpy._utils`, and `_combine_categories`.
- Aggregation names are exactly `count_nonzero`, `mean`, `sum`, `var`, defined once as the members of a single runtime aggregation-name alias.

## Validation
- Axis is validated by the axis helper after the default is applied. It compares by equality against 0, 1, `obs`, and `var`, so numeric equivalents such as 1.0 are accepted.
- Mask is validated by the existing mask helper (boolean dtype, name exists, length matches the grouping axis). Validation checks type and shape only, never polarity.
- Function names must belong to the aggregation-name alias; duplicates are accepted and collapse.
- `dof` must be non-negative. It is checked once, in the variance computation, and only when variance is requested. Entry points do not repeat the check.
- At most one of `layer`, `obsm`, `varm` is given (not None). An empty-string key counts as given.
- `varm` requires axis 1; `obsm` requires axis 0. These checks use the same not-None rule.
- Source checks never use truthiness.

## Error handling
- Invalid axis: ValueError, with the message "`axis` must be either 0, 1, 'obs', or 'var', was" followed by the repr of the given value (for example 'foo').
- Unknown function name: ValueError naming the unknown names and listing the allowed names.
- More than one source given: TypeError with the message "Please only provide one (or none) of varm, obsm, or layer".
- `varm` with axis other than 1: ValueError "varm can only be used when axis is 1".
- `obsm` with axis other than 0: ValueError "obsm can only be used when axis is 0".
- A given key that is absent, including an empty-string key: the key lookup's KeyError propagates. It is never replaced by X or ignored.
- Negative `dof`: an assertion-style failure inside the variance computation. Calls that do not request `var` do not check `dof`.
- Mask errors come unchanged from the existing mask helper.
- Check order: axis, mask, source conflict, axis/source compatibility.

## Documentation
- The docstring follows the scanpy style of the other get functions (Params, Returns, Examples) and describes the axis forms, mask polarity, `dof`, and output layers.
- If it describes groups whose size equals `dof`, it must state the Reliability rule exactly: NaN when the variance is zero, positive infinity when it is positive. It must not state any other outcome.
- Every docstring example must run under doctest collection. Grouping columns and mask names must belong to the table selected by the example's axis (obs for axis 0, var for axis 1).
- The get API page lists `aggregate`.
- Release notes: in `docs/release-notes/1.10.0.md`, under the release section headed "the future", add exactly one bullet to the Features list, matching the neighbouring bullets. The bullet is required. It must contain a function cross-reference to `aggregate` describing the function; the PR reference tag used by neighbouring Features bullets, carrying the PR number from the task's PR metadata; and at least one author tag in the neighbouring bullets' form, one per credited contributor named in the PR metadata (the PR author, and contributors named in its body or commits). A bullet without an author tag fails. Placeholder text such as "TBD" and guessed names are not allowed.

## Reliability
- Only observed group combinations are reported.
- Masked-out rows contribute zero; True rows contribute normally; masked-out groups are kept with zero aggregates; denominators are full group sizes including masked rows.
- Constant groups have exactly zero variance by the precision rule, unless the group size equals `dof`.
- When a group size equals `dof` (for example a singleton with the default `dof` of 1), the precision-rule variance is scaled by n / (n - `dof`), which divides by zero. The result is NaN if the precision-rule variance is zero (any constant group, including a singleton), and positive infinity if it is positive. This is identical for dense input, sparse input, and the reference arithmetic. Do not special-case these groups beyond this rule.

## Maintainability
- Code lines in new and modified Python and test modules are at most 88 columns. String and docstring lines are exempt.
- Code must pass the repository's ruff-format hook unchanged: wrap long calls, assertions, and parametrize lists in the formatter's style.
- No unused imports, variables, or helpers remain.

## Behavioral acceptance criteria
- A default AnnData call groups observations: result rows are groups, layers are keyed by requested names, X is absent, obs holds group columns as categoricals, and var equals the source var.
- Grouping over variables (`var` or 1) returns the transpose of the axis-0 result computed on the transposed input: obs equals source obs, var holds groups.
- Mask polarity: True rows contribute to sums, counts, and means; False rows contribute zero to sums and counts but still count toward group size. An all-False mask yields zero sums for every group.
- A mask given by column name and one given as a boolean array give identical results; an all-masked group appears with zero sums.
- Layer input with axis 1 uses the transposed layer; obsm input with axis 0 keeps the source var; varm input with the default axis matches the transposed X result.
- A `layer`, `obsm`, or `varm` given as an empty string raises KeyError rather than aggregating X.
- Dense and sparse (any scipy sparse type) inputs give the same values for all four aggregations on both axes, including NaN for zero-variance groups and positive infinity for nonzero-spread groups whose size equals `dof`.
- Mean and variance match pandas groupby results within absolute tolerance 1e-5; count_nonzero matches the count of nonzero entries; constant groups give exactly zero variance unless their size equals `dof`, in which case they give NaN.
- Dtypes: with a mask and float32 data, the sum and count_nonzero layers are float32; without a mask, the sum layer is float64 for float32 data.
- Label-table categories: a user-ordered categorical grouping column lists its categories in the user's order in the label table (observed values only), not re-sorted by value.
- Datetime group labels use the pandas timestamp text form.
- The AnnData result equals the result of the public `aggregate` applied to the same source matrix and combined categorical with the same `func`, `mask`, and `dof`.
- Matrix input returns a mapping with one array per requested name, with rows per category.
- Registration is reachable: the public `aggregate` accepts registration for the dense array type and the scipy sparse base type, and calling it with those inputs uses the matrix implementation without a type check in the public function.
- Multi-column grouping reports only observed combinations, labeled with underscore-joined values.
- Duplicate function names are accepted; unknown names are rejected.
- Each Error handling case raises the stated type with the stated message.
- `_resolve_axis` returns a pair of the integer axis and the axis name, for example (0, `obs`) and (1, `var`).
- The public export list is sorted, with `aggregate` at its sorted position.
- The 1.10.0 release notes contain one new Features bullet for `aggregate` with the PR tag and at least one author tag per credited contributor.

## Test requirements
- Add the test module `scanpy/tests/test_aggregated.py`, matching the implementation module name, parametrized over axis, array types, and metrics.
- Reuse shared test helpers: the array-type parametrization `ARRAY_TYPES_MEM` from `scanpy/testing/_pytest/params.py`, and the existing assertion and data helpers under `scanpy/testing`.
- Cover: mask by name and by value give equal results; mask polarity asserted with explicit expected values (True rows included, all-False group has zero sums), not only by comparing mask forms; axis as string and as integer give equal results; layer, obsm, and varm entries; the invalid-axis message; pandas comparison at 1e-5; the TypeError for conflicting sources; axis/source mismatch errors; an empty-string source key raises rather than falling back to X; matrix dispatch; AnnData-to-matrix consistency through the public `aggregate`; the `_resolve_axis` pair return; `_combine_categories` label output, including preserved category order for a user-ordered categorical column; the mask-dependent dtype of sum and count_nonzero; the dof-size variance behavior for dense and sparse input.
- Dof-size cases: for dense and sparse input, a group whose size equals `dof` and whose values are all identical must have NaN variance; a group whose size equals `dof` and whose values differ must have positive infinity variance.
- Only a group whose rows all have identical values may be asserted as constant or as exactly zero variance. A group with random or differing values must not be asserted to have zero variance.
- Locate expected results by group, never by source row position. For AnnData output, select a group by its label in the result's observation index. For matrix output, select a group by its position among the input categorical's categories. Do not index a result with the position of a label in the source grouping values, because result rows equal the observed groups, not the source rows.
- The repository's signature-convention and doctest checks must pass for the new public function.
