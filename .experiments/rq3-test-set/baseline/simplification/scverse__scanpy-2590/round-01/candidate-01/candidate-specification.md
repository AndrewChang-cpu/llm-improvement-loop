# Aggregation via group-by in `sc.get`

## Goals
- Provide public `aggregate`, exported from `scanpy.get`, that computes grouped summaries of an AnnData matrix (for pseudobulking and plotting) and returns a new AnnData with one row per group.
- Provide the same aggregation for a plain in-memory matrix (dense array or any scipy sparse type), returning one array per requested aggregation.
- Support four aggregations, individually or together: `sum`, `mean`, `var` (sample variance by default), and `count_nonzero`.
- Let callers choose the source (X, a layer, an obsm entry, or a varm entry), the grouping axis, an optional mask, and the variance degrees of freedom.

## Scope
In scope:
- AnnData input, and dense or scipy sparse input of any sparse type (csr, csc, coo, lil, dok, and others), on both axes.
- Grouping by one or several columns of the grouping-axis annotation table.
- Source selection among X, `layer`, `obsm`, and `varm`, with at most one of `layer`, `obsm`, `varm` given.
- Masking by a boolean array or by the name of a boolean column; `dof` for variance.
- The documentation changes under Module architecture, including the release-notes entry.

Out of scope (do not implement):
- Weighted aggregation.
- Keeping group combinations that do not occur in the data.
- Passing a pandas Series directly as the grouping key.
- Aggregations beyond the four above, such as min, max, std, nan-aware variants, or mean of nonzero values.
- Dask or out-of-core execution.
- Renaming `count_nonzero`.

## Assumptions
- Groups are the combinations of grouping-column values that occur in the data.
- The existing mask helper in `scanpy/get/get.py` and the shared utilities in `scanpy/_utils/__init__.py` are reused, not reimplemented.
- Only numpy, pandas, anndata, and scipy.sparse are used, all already used by scanpy.

## Terminology
- **Grouping axis**: the axis whose annotation table holds the grouping columns. Axis 0 (`obs`) groups observations; axis 1 (`var`) groups variables. The result has one row per group along this axis.
- **Feature axis**: the other axis. Its annotation table is carried into the output.
- **Axis value**: 0 or `obs` selects axis 0; 1 or `var` selects axis 1. If the axis is not given, it defaults to 1 when `varm` is truthy (a provided, non-empty key) and 0 otherwise. Truthiness applies only to this default.
- **Source given**: a `layer`, `obsm`, or `varm` argument is given when its value is not None. An empty string is a given value; it is looked up as a key, and a missing key fails rather than being ignored.
- **Aggregation name**: one of `count_nonzero`, `mean`, `sum`, `var`.
- **Group label**: the values of the grouping columns for one group, each as pandas holds it in that column's categories, joined with underscores in grouping-column order. For datetime columns this is the pandas timestamp text form (for example `2020-01-01 00:00:00`), not the numpy datetime64 form.
- **Mask semantics**: a mask entry of True keeps its row; False marks its row as masked out.
- **Masked-out row**: a row along the grouping axis whose mask entry is False. It contributes zero to sums and counts but still counts toward its group's size.

## Workflows
Dispatch: the public `aggregate` dispatches on the type of its first positional argument. An AnnData argument runs the AnnData path; a dense array or scipy sparse matrix runs the matrix path. The public function performs no manual type check and converts no other argument types.

AnnData path, in order:
1. Resolve the axis, applying the default from Terminology if not given. Reject any value other than 0, 1, `obs`, or `var`.
2. If a mask is given, validate it with the existing mask helper against the grouping axis. A string names a boolean column of that axis's annotation table; an array must be boolean with length equal to the grouping axis.
3. If more than one of `layer`, `obsm`, `varm` is given, raise a TypeError.
4. Select the source so its rows are the grouping-axis items:
   - `varm` given: require axis 1; use the varm entry without transposition.
   - `obsm` given: require axis 0; use the obsm entry as-is.
   - `layer` given: use the layer, transposed if axis is 1.
   - Otherwise use X, transposed if axis is 1.
5. Build group labels from the grouping columns of the grouping-axis table. Convert each column to a categorical with unused categories removed. Candidate groups are the cross product of the categories, with the first named column varying slowest; keep only combinations that occur. Each label follows Terminology. Store one combined categorical per row (categories are the observed labels in group order) and the group-label table.
6. Compute the requested aggregations by applying the public `aggregate` to the source matrix, with `by` set to the combined categorical and `func`, `mask`, and `dof` passed through. Dispatch must go through the public function, never by naming the matrix implementation, so that types registered on it are honored.
7. Build the result: one layer per aggregation name and no X. For axis 0, groups are rows and the source var table is the var table. For axis 1, the result is transposed, so the source obs table is its obs and groups are its var.

Matrix path (dense or sparse input; `by` is a categorical with one entry per row; no axis):
- Build a membership matrix with one row per category and one column per input row. An entry is 1 when the row belongs to the category and is kept (mask True, or no mask given), and 0 when the row is masked out (mask False). Masked-out rows still count toward the category's total size.
- Normalize `func` to a set of names once, here; duplicates collapse. Reject names outside the allowed set.
- `sum`: membership product with the data, as a dense array.
- `count_nonzero`: membership product with the nonzero pattern of the data.
- `mean`: sum divided by n, the total number of rows in the category including masked-out rows.
- `var`: compute the membership-weighted sum of the data and of the squared data as dense arrays first (squaring sparse data with the sparse element-wise power operation). Divide both by n to get the mean and mean of squares; var is the mean of squares minus the squared mean. Apply the precision rule to this dense result. Then, if `dof` is not zero, multiply by n / (n − `dof`) as a dense operation.
- If both `mean` and `var` are requested, compute the mean once.
- Categories with no rows are not filtered on this path.

Pseudocode (describes the arithmetic; not code to copy):
```
for each group g:
    n = number of rows in g, including masked-out rows
    mean = (sum of kept values) / n
    mean_sq = (sum of squared kept values) / n
    var = mean_sq - mean * mean
    precision = 2^43 if the source dtype is float64 else 2^21
    if precision * var < mean * mean: var = 0
    if dof != 0: var = var * n / (n - dof)   # see Reliability when n == dof
```

A group whose rows are all masked out is still reported, with zero sums, counts, mean, and variance, unless its size equals `dof`; then Reliability applies.

## Data model
- Group-label table: the index is the group label, in group order and matching the result rows. It has one column per grouping column, each a categorical whose categories are the observed values of that column, unused values removed. Categories keep the source column's order: a user-ordered categorical keeps its user order, and a non-categorical column uses sorted order. Do not re-sort categories by value.
- Combined categorical (matrix path input): categories are the observed group labels in group order.
- Aggregation layers: keyed by aggregation name, one per requested name. Each is a numeric array with groups as rows and features as columns, before any axis-1 transposition. `count_nonzero` may stay sparse when the source is sparse; `sum`, `mean`, and `var` are dense. Dtypes follow Implementation constraints.
- The AnnData result has no X.
- Feature annotations come from the source: for axis 0 (including obsm input), the source var table with its names; for axis 1 (including varm input), the source obs table. No synthetic feature names are generated.
- The source AnnData is not modified.

## API contracts
- Public name `aggregate`, exported from `scanpy.get`; it is the dispatch point described in Workflows.
- First positional parameter: named `adata` in the AnnData form and annotated as AnnData; it is dispatched and must be passed positionally. The matrix implementations name it `data`. Passing it by keyword is not part of the contract.
- `by`: a name or collection of names of grouping columns (AnnData input); a categorical with one entry per row (matrix input). `by` and `func` are positional-or-keyword.
- `func`: one aggregation name or a collection of names.
- Keyword-only parameters:
  - `axis`: unset (default), 0, 1, `obs`, or `var`. Matrix input does not take it.
  - `mask`: unset, a boolean array, or a string naming a boolean column of the grouping-axis table (string form for AnnData input only). True keeps a row; False masks it. Polarity is never inverted.
  - `dof`: non-negative integer, default 1.
  - `layer`, `obsm`, `varm`: optional string keys. Unset (None) means not given; any other value, including an empty string, is looked up. Matrix input does not take them.
- No other parameters, such as a dtype option.
- Return: an AnnData for AnnData input; a mapping from aggregation name to array for matrix input.

## Module architecture
- Implementation in the new private module `scanpy/get/_aggregated.py`. The package initializer `scanpy/get/__init__.py` imports `aggregate` from it and lists `aggregate` in its public exports.
- The export list keeps its sorted order: insert `aggregate` after the underscore-prefixed names and before `obs_df`. Do not append or prepend it.
- The public `aggregate` is the single-dispatch function. Its default implementation is the AnnData implementation. The matrix implementation is registered on the public function for the dense array type and the scipy sparse base type, covering all sparse subtypes.
- Do not add a second private dispatcher, a manual type check inside the public function, or an argument-rewriting wrapper.
- The AnnData implementation reaches the matrix path by re-entering the public `aggregate` with the source matrix (Workflows step 6). It must not call the matrix implementation directly.
- The module contains: the AnnData implementation; the matrix implementation; a helper object that holds the membership matrix and computes the moments; a helper that builds the membership matrix from codes and optional mask weights; and `_combine_categories`, which combines grouping columns into one categorical and label table.
- `_resolve_axis` lives in `scanpy/_utils/__init__.py`. Append it at the end of that module as a plain function, without a new section banner and without placing it under an unrelated banner.
- Mask validation reuses the existing helper in `scanpy/get/get.py`.
- Dependency direction: the new module imports from `scanpy._utils` and the get module; the package initializer imports the new module; nothing imports upward. Non-test modules never import test packages or test helpers, including the test submodules of anndata and `scanpy.testing`.
- Changed files, exactly: the new implementation module; the new test module; the shared utilities module; the package initializer; the get API documentation page; and the 1.10.0 release-notes file. No other files change.

## Implementation constraints
- Sparse sources stay sparse only through the membership products. Convert products to dense arrays before any subtraction, precision comparison, or dof scaling in the variance path. Never apply dof scaling to a sparse array, because implicit zeros would not become NaN.
- Element-wise power of sparse data uses the sparse power operation, because the `**` operator is unsupported for sparse matrices.
- No Python loops over groups or rows; aggregation is a sparse membership product.
- Transposition happens before aggregation (for axis 1 on X or a layer, not on varm) and on the result for AnnData output with axis 1.
- The variance precision constant depends on the source dtype: float64 versus other.
- Membership weight dtype: with a mask, the boolean mask is converted to 32-bit floats; without a mask, the weights are 64-bit floats equal to one. Sum and count_nonzero dtypes follow from these weights under ordinary product promotion with the data. Masked float32 data therefore gives float32 sums, and unmasked float32 data gives float64 sums. Means divide by integer group sizes and are 64-bit floats.
- Every imported name must be used. Remove imports the final code no longer uses, including names used only in annotations that the final signatures drop. The repository's lint configuration checks unused imports.
- Names used solely in annotations (collection and iterable types, the NDArray type) go in the `TYPE_CHECKING` block. The aggregation-name Literal alias and the array-union alias are runtime module-level aliases and stay outside that block, because the allowed-name check reads the aggregation-name alias at runtime.
- No new third-party dependencies and no packaging changes.

## Dependencies
- numpy, pandas (categoricals), anndata, and scipy.sparse. No new packages.
- Use anndata through its public `utils` submodule; the dense conversion is its `asarray` function. Do not use anndata's test helpers in runtime code.

## Naming
- Private implementation module `_aggregated`; private helpers `_resolve_axis` (in `scanpy._utils`) and `_combine_categories`.
- Aggregation names are exactly `count_nonzero`, `mean`, `sum`, `var`, defined once as the members of a single runtime aggregation-name alias.

## Validation
- The axis helper validates the axis after the default is applied. Values compare by equality against 0, 1, `obs`, and `var`, so numeric equivalents such as 1.0 are accepted.
- The existing mask helper validates the mask (boolean dtype, name must exist, length must match the grouping axis). It checks type and shape only, never polarity.
- Each function name must be in the aggregation-name alias; duplicates are accepted.
- `dof` must be non-negative. The check runs once, in the variance computation, and only when variance is requested (see Error handling). Entry points do not repeat it.
- At most one of `layer`, `obsm`, `varm` is given, where "given" means not None. An empty-string key counts as given.
- `varm` given requires axis 1; `obsm` given requires axis 0. These checks use the same not-None rule.
- Source checks never use truthiness.

## Error handling
- Invalid axis: ValueError with the message "`axis` must be either 0, 1, 'obs', or 'var', was" followed by the repr of the given value (for example 'foo').
- Unknown function name: ValueError naming the unknown names and listing the allowed names.
- More than one of `layer`, `obsm`, `varm` given: TypeError with the message "Please only provide one (or none) of varm, obsm, or layer".
- `varm` with axis other than 1: ValueError "varm can only be used when axis is 1".
- `obsm` with axis other than 0: ValueError "obsm can only be used when axis is 0".
- A given key that is absent, including an empty-string key for `layer`, `obsm`, or `varm`: the key lookup's KeyError propagates. It must never fall back to X or be ignored.
- Negative `dof`: an assertion-style failure inside the variance computation. Calls that do not request `var` do not check `dof`.
- Mask errors come unchanged from the existing helper.
- Check order: axis, mask, source conflict, axis/source compatibility.

## Documentation
- The docstring follows scanpy's style for the get functions (Params, Returns, Examples) and describes the axis forms, the mask (True keeps a row, False masks it), `dof`, and the output layers.
- If it describes groups whose size equals `dof`, it must state the Reliability rule exactly: NaN when the variance is zero, positive infinity when it is positive. It must not state another outcome.
- Every docstring example must run under the repository's doctest collection. Grouping columns and mask names must belong to the table selected by the example's axis (obs for axis 0, var for axis 1).
- The get API page lists `aggregate`.
- Release notes: `docs/release-notes/1.10.0.md`, in the section headed "the future". Add exactly one bullet to its Features list, matching the existing bullet format. The bullet is required and must contain:
  - a function cross-reference to `aggregate` describing the new function;
  - the PR reference tag used by neighboring Features bullets, carrying the PR number from the task's PR metadata;
  - at least one author tag in the form neighboring bullets use. Each credited contributor named in the task's PR metadata (the PR author, and contributors named in its body or commits) gets one author tag, using the names given there.
  Placeholder text such as "TBD" and guessed names are not allowed.

## Reliability
- Only observed group combinations are reported.
- Masked-out rows contribute zero; True rows contribute normally; fully masked groups are kept with zero aggregates; denominators are full group sizes including masked rows.
- Constant groups have exactly zero variance by the precision rule, unless the group size equals `dof`.
- When a group size equals `dof` (for example a singleton with the default `dof` of 1), the variance is first computed by the precision rule, then scaled by n / (n − `dof`), which divides by zero. The result is NaN if the precision-rule variance is zero (any constant group, including a singleton), and positive infinity if it is positive. This is identical for dense input, sparse input, and the reference arithmetic. Apply no further special cases.

## Maintainability
- Code lines in new and modified Python and test modules are at most 88 columns. String and docstring lines are exempt.
- Formatting must leave the repository's ruff-format hook with no changes: wrap long calls, assertions, and parametrize lists in the formatter's style.
- No unused imports, variables, or helpers remain in new or modified modules.

## Behavioral acceptance criteria
- A default call on AnnData groups observations: result rows are groups, layers are keyed by requested names, X is absent, obs holds the group columns as categoricals, and var equals the source var.
- Axis `var` or 1 returns the transpose of the axis-0 result computed on the transposed input: obs equals the source obs, and var holds the groups.
- Mask polarity: True rows contribute to sums, counts, and means; False rows contribute zero to sums and counts but still count toward group size. A mask that is False for every row yields zero sums for every group.
- A mask given by column name and one given by boolean array give identical results. A fully masked group appears with zero sums.
- Layer input with axis 1 uses the transposed layer; obsm input with axis 0 keeps the source var; varm input with the default axis matches the transposed result of the equivalent X computation.
- A `layer`, `obsm`, or `varm` given as an empty string raises the key lookup's KeyError rather than aggregating X.
- Dense and sparse inputs (any scipy sparse type) give the same values for all four aggregations on both axes, including NaN for zero-variance groups and positive infinity for nonzero-spread groups whose size equals `dof`.
- Means and variances match pandas groupby results within absolute tolerance 1e-5; count_nonzero matches the count of nonzero entries; constant groups give exactly zero variance unless their size equals `dof`, in which case they give NaN.
- Dtypes: with a mask and float32 data, the sum and count_nonzero layers are float32; without a mask, the sum layer is float64 for float32 data.
- For a user-ordered categorical grouping column, the label-table column lists its categories in the user's order (observed values only).
- Datetime grouping columns use the pandas timestamp text form in labels.
- The AnnData result equals applying the public `aggregate` to the same source matrix and combined categorical with the same `func`, `mask`, and `dof`.
- Matrix input returns a mapping with one array per requested name, with rows per category.
- Registration: the public `aggregate` accepts registration for the dense array type and the scipy sparse base type; calling it with those inputs uses the matrix implementation without a type check in the public function.
- Multi-column grouping reports only observed combinations, labeled with underscore-joined values.
- Duplicate function names are accepted; unknown names are rejected.
- Each error case in Error handling raises the stated type with the stated message.
- `_resolve_axis` returns a pair (integer axis, axis name), for example 0 with `obs` and 1 with `var`.
- The public export list is sorted, with `aggregate` at its sorted position.
- The 1.10.0 release-notes file contains one new Features bullet for `aggregate` with the PR tag and one author tag per credited contributor.

## Test requirements
- Add `scanpy/tests/test_aggregated.py`, matching the implementation module name, parametrized over axis, array types, and metrics.
- Reuse shared helpers: the array-type parametrization `ARRAY_TYPES_MEM` from `scanpy/testing/_pytest/params.py`, and the assertion and data helpers under `scanpy/testing`.
- Cover: mask by name and by value give equal results; mask polarity asserted with explicit expected values (a group whose rows are masked False has zero sums, and True rows are included), not only by comparing the two mask forms; axis by string and by integer; layer, obsm, and varm entries; the invalid-axis message; pandas comparison at 1e-5; the TypeError for conflicting sources; axis/source mismatch errors; an empty-string source key raising rather than falling back to X; matrix dispatch; AnnData-to-matrix consistency through the public `aggregate`; the `_resolve_axis` pair; `_combine_categories` label output, including preserved category order for a user-ordered column; mask-dependent dtypes of sum and count_nonzero; and dof-size variance for dense and sparse input.
- Dof-size cases: for dense and sparse input, a group whose size equals `dof` and whose values are identical has NaN variance; a group whose size equals `dof` and whose values differ has positive infinity variance.
- Assert exactly zero variance only for a group whose rows all have identical values in the test data. Never assert zero variance for random or differing values.
- Locate expected results by group, never by source row position. For AnnData output, select a group by its label in the result's observation index. For matrix output, select a group by its position among the input categorical's categories. Do not index a result with the position of a label in the source grouping values, because result rows equal the observed groups, not the source rows.
- The repository's signature-convention and doctest checks must pass for the new public function.
