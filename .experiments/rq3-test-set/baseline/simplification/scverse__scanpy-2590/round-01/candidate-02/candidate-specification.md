# Aggregation via group-by in `sc.get`

## Goals
- Provide public function `aggregate`, exported from the `scanpy.get` package, that computes grouped summaries of an AnnData matrix (for pseudobulking and plotting) and returns a new AnnData with one row per group.
- Provide the same aggregation for a plain in-memory matrix (dense array or any scipy sparse type), returning one array per requested aggregation.
- Support four aggregations, individually or together: `sum`, `mean`, `var` (sample variance by default), and `count_nonzero`.
- Let callers choose the source matrix (X, a layer, an obsm entry, or a varm entry), the grouping axis, an optional mask, and the variance degrees of freedom.

## Scope
In scope:
- AnnData input, and dense or scipy sparse input of any sparse type (csr, csc, coo, lil, dok, and others), for all four aggregations on both axes.
- Grouping by one column or several columns of the grouping-axis annotation table.
- Source selection among X, `layer`, `obsm`, and `varm`, with at most one of the three given.
- Masking by boolean array or boolean column name; `dof` for variance.
- Documentation changes listed under Module architecture, including the release-notes entry.

Out of scope (do not implement): weighted aggregation; keeping group combinations absent from the data; passing a pandas Series directly as the grouping key; other aggregations (min, max, std, nan-aware variants, mean of nonzero values); Dask or out-of-core execution; renaming `count_nonzero`.

## Assumptions
- Groups are the combinations of grouping-column values that occur in the data.
- The existing mask helper in `scanpy/get/get.py` and the shared utilities module `scanpy/_utils/__init__.py` are reused, not reimplemented.
- Only numpy, pandas, anndata, and scipy.sparse are used, all already used by scanpy.

## Terminology
- **Grouping axis**: the axis whose annotation table holds the grouping columns. Axis 0 (`obs`) groups observations; axis 1 (`var`) groups variables. The aggregated matrix has one row per group along this axis.
- **Feature axis**: the other axis. Its annotation table is carried into the output.
- **Axis value**: 0 or `obs` selects axis 0; 1 or `var` selects axis 1. When the axis is not given, it is derived: 1 if `varm` is truthy (a provided, non-empty key), otherwise 0. Truthiness is used only for this default.
- **Source given**: a `layer`, `obsm`, or `varm` argument is given when its value is not None. An empty string is a given value and is looked up as a key; a missing key fails rather than being ignored.
- **Aggregation name**: one of `count_nonzero`, `mean`, `sum`, `var`.
- **Group label**: the grouping-column values for one group, each as text in the form pandas holds it in that column's categories, joined with underscores in grouping-column order. Datetime values use the pandas timestamp text form (for example `2020-01-01 00:00:00`), not numpy datetime64 text.
- **Mask semantics**: a mask entry of True keeps its row; False marks it masked out. The mask selects rows, as the repository's other `mask_var`-style parameters do.
- **Masked-out row**: a row whose mask entry is False. It is excluded from sums and counts, contributes zero, and still counts toward its group's size.

## Workflows
Dispatch: the public `aggregate` is the single dispatch point on its first positional argument. An AnnData argument runs the AnnData path; a dense array or scipy sparse matrix runs the matrix path. The public function performs no manual type check and converts no other argument types.

AnnData path, in order:
1. Resolve the axis, applying the default from Terminology. Values other than 0, 1, `obs`, or `var` are rejected.
2. If a mask is given, validate it with the existing mask helper against the grouping axis name. A string names a boolean column of that axis's annotation table; an array must be boolean with length equal to the grouping axis.
3. If more than one of `layer`, `obsm`, `varm` is given (not None), raise TypeError.
4. Select the source matrix so its rows are the grouping-axis items:
   - `varm` given: require axis 1; use the varm entry without transposition.
   - `obsm` given: require axis 0; use the obsm entry as-is.
   - `layer` given: use the layer; transpose it if axis is 1.
   - Otherwise use X; transpose it if axis is 1.
5. Build group labels from the grouping columns. Convert each to a categorical with unused categories removed. Candidate groups are the cross product of categories, with the first named column varying slowest; keep only observed combinations. Form labels as in Terminology. Store one combined categorical per row, whose categories are the observed labels in group order, and the group-label table.
6. Compute the requested aggregations by applying the public `aggregate` to the source matrix, with `by` set to the combined categorical and `func`, `mask`, and `dof` passed through. This path reaches the matrix implementation only through public dispatch, never by calling it by name, so types registered on the public function are honored for every source.
7. Build the result AnnData: one layer per aggregation name, no X. For axis 0, groups are rows and the source var table is the var. For axis 1, the result is transposed: the source obs table is obs and groups are var.

Matrix path (`by` is a categorical with one entry per row, no axis; reached through registration in Module architecture):
- Build a membership matrix with one row per category and one column per input row. An entry is 1 when its row belongs to the category and is kept by the mask (True, or no mask given), and 0 when its row is masked out. Masked-out rows still count toward the category's total size.
- Normalize `func` to a set of names once; duplicates collapse. Names outside the allowed set are rejected.
- `sum`: membership product with the data, returned dense.
- `count_nonzero`: membership product with the nonzero pattern of the data.
- `mean`: sum divided by n, where n is the total row count per category, including masked-out rows.
- `var`: convert the membership-weighted sum of data and of squared data to dense arrays first, squaring sparse data with the sparse element-wise power operation. Divide both by n to get the mean and the mean of squares; var is mean of squares minus mean squared. Apply the precision rule to the dense result. Then, if `dof` is not zero, multiply by n / (n - `dof`) as a dense operation.
- If both `mean` and `var` are requested, compute the mean once and reuse it.
- Categories with no rows are not filtered on this path.

Pseudocode (describes the arithmetic; not code to copy):
```
for each group g:
    n = rows in g, including masked-out rows
    mean = (sum of kept values) / n
    mean_sq = (sum of squared kept values) / n
    var = mean_sq - mean * mean
    precision = 2^43 if the source dtype is float64 else 2^21
    if precision * var < mean * mean: var = 0
    if dof != 0: var = var * n / (n - dof)   # see Reliability when n == dof
```

## Data model
- Group-label table: index is the group label, in group order, matching the result rows. One column per grouping column, each a categorical whose categories are the observed values (unused values removed). Categories keep the source column's order: a user-ordered categorical keeps its user order, and a non-categorical column uses sorted order. Do not re-sort categories by value.
- Combined categorical (matrix path input): categories are the observed group labels in group order.
- Aggregation layers: keyed by aggregation name, one per requested name. Each is a numeric array with groups as rows and features as columns, before any axis-1 transposition. `count_nonzero` may stay sparse when the source is sparse; `sum`, `mean`, and `var` are dense. Dtypes follow Implementation constraints.
- The AnnData result has no X.
- Feature annotations come from the source. For axis 0 (including obsm input), the var table is the source var table, with its names. For axis 1 (including varm input), the obs table is the source obs table. No synthetic feature names are generated.
- The source AnnData is not modified.

## API contracts
- Public name `aggregate`, exported from the `scanpy.get` package. It is the dispatch point described in Workflows.
- First positional parameter: for the AnnData form it is named `adata` and annotated as AnnData, and it must be passed positionally. The matrix implementations name it `data`. Passing the first argument by keyword is not part of the contract.
- `by` and `func` are positional-or-keyword parameters. `by` is a name or collection of names of grouping columns (AnnData input), or a categorical with one entry per row (matrix input). `func` is one aggregation name or a collection of names.
- Keyword-only parameters:
  - `axis`: unset (default), 0, 1, `obs`, or `var`. Matrix input does not take it.
  - `mask`: unset, a boolean array, or a string naming a boolean column of the grouping-axis table (string form only for AnnData input). True entries keep their rows; False entries mark rows as masked out. Polarity is never inverted.
  - `dof`: non-negative integer, default 1.
  - `layer`, `obsm`, `varm`: optional string keys. Unset (None) means not given; any other value, including an empty string, is a key that is looked up. Matrix input does not take them.
- No other parameters (for example, no dtype option).
- Return: an AnnData for AnnData input; a mapping from aggregation name to array for matrix input.

## Module architecture
- Implementation in a new private module `scanpy/get/_aggregated.py`, exposed through the package initializer. The initializer imports `aggregate` alongside the existing get functions and lists it in its public exports.
- The initializer's export list keeps its sorted order. `aggregate` goes at its sorted position, after the underscore-prefixed names and before `obs_df`; it is not appended or placed first.
- The public `aggregate` is the single-dispatch function. Its default implementation is the AnnData implementation. The matrix implementation is registered on it for the dense array type and the scipy sparse base type, so all sparse subtypes are covered. Registration is reachable through the public name.
- Do not create a second private dispatcher, a manual type check inside the public function, or an argument-rewriting wrapper.
- The AnnData implementation re-enters the public `aggregate` with the source matrix (Workflows step 6). It must not call the matrix implementation directly, because that bypasses the registry.
- The module contains: the AnnData implementation; the matrix implementation; a helper object that holds the membership matrix and computes the moments; a helper that builds the membership matrix from codes and optional mask weights; and `_combine_categories`, which combines grouping columns into one categorical and label table.
- The axis helper `_resolve_axis` lives in `scanpy/_utils/__init__.py`. Append it after the module's last existing definition as a plain function. Do not place it under an existing section banner, and do not add a new one.
- Mask validation reuses the existing helper in `scanpy/get/get.py`.
- Dependency direction: the new module imports from `scanpy._utils` and the get module; the package initializer imports the new module; nothing imports upward. Non-test modules never import test packages or test helpers, including anndata's test submodules and `scanpy.testing`. Test helpers are imported only by test modules.
- Complete set of changed files: the new private implementation module; the new test module; the shared utilities module (axis helper appended); the package initializer (import and export); the get API documentation page (lists `aggregate`); and the 1.10.0 release-notes file (one Features bullet). No other files change.

## Implementation constraints
- Sparse sources stay sparse through membership products only. Convert products to dense arrays before any subtraction, precision comparison, or dof scaling in the variance path. Do not apply dof scaling to sparse arrays, because implicit zeros would not become NaN.
- Element-wise power of sparse data uses the sparse power operation, because the `**` operator is unsupported for sparse matrices.
- No Python loops over groups or rows; aggregation is a sparse membership product.
- Transposition happens before aggregation (axis 1 on X or a layer, not on varm) and on the result for AnnData output with axis 1.
- The variance precision constant depends on the source dtype (float64 versus other).
- Membership weight dtype: with a mask, the boolean mask is converted to 32-bit floats; without a mask, the weights are 64-bit floats equal to one. `sum` and `count_nonzero` dtypes follow from these weights under ordinary product promotion with the data: masked float32 data gives float32 sums, and unmasked float32 data gives float64 sums. The mean divides by integer group sizes and is a 64-bit float.
- Imports: every imported name must be used. Remove imports the final code does not use, including names imported only for annotations that the final signatures no longer use. The repository's lint configuration enforces unused-import checks.
- Only the collection, iterable, and NDArray names used solely in annotations go inside the `TYPE_CHECKING` block. The aggregation-name Literal alias and the array-union alias are runtime module-level aliases, not under `TYPE_CHECKING`, because the allowed-name check derives its set from the aggregation-name alias at runtime.
- No new third-party dependencies and no packaging changes.

## Dependencies
- Uses numpy, pandas (categoricals), anndata, and scipy.sparse. No new packages.
- Use anndata through its public `utils` submodule; the dense conversion is that submodule's `asarray` function. Do not use anndata's test helper modules in runtime code.

## Naming
- The implementation module is private and named `_aggregated`. The axis helper is the private function `_resolve_axis` in `scanpy._utils`. The label helper is the private function `_combine_categories`.
- Aggregation names are exactly `count_nonzero`, `mean`, `sum`, and `var`, defined once as members of a single runtime aggregation-name alias.

## Validation
- Axis is validated by the axis helper after the default is applied. Values are compared by equality with 0, 1, `obs`, and `var`, so numeric equivalents such as 1.0 are accepted.
- Mask is validated by the existing mask helper (boolean dtype, name exists, length matches the grouping axis). Validation checks type and shape only; it never changes polarity.
- Each function name must be in the aggregation-name alias; duplicates are accepted and collapse.
- `dof` must be non-negative. The check runs once, in the variance computation, and only when variance is requested (see Error handling). Entry points do not repeat it.
- At most one of `layer`, `obsm`, `varm` is given, where "given" means not None. An empty-string key counts as given.
- When `varm` is given the axis must be 1; when `obsm` is given the axis must be 0. These checks use the same not-None rule.
- Source checks never use truthiness; truthiness applies only to the default-axis derivation.

## Error handling
- Invalid axis: ValueError with message "`axis` must be either 0, 1, 'obs', or 'var', was" followed by the repr of the given value (for example 'foo').
- Unknown function name: ValueError naming the unknown names and listing the allowed names.
- More than one of `layer`, `obsm`, `varm` given: TypeError with message "Please only provide one (or none) of varm, obsm, or layer".
- `varm` given with axis other than 1: ValueError "varm can only be used when axis is 1".
- `obsm` given with axis other than 0: ValueError "obsm can only be used when axis is 0".
- A given key that is absent, including an empty-string key: the key lookup's KeyError propagates. It must not be silently replaced by X or ignored.
- Negative `dof`: an assertion-style failure inside the variance computation. Calls that do not request `var` do not check `dof`.
- Mask errors come unchanged from the existing mask helper.
- Check order: axis, mask, source conflict, axis/source compatibility.

## Documentation
- The docstring follows the scanpy style of the other get functions (Params, Returns, Examples) and describes the axis forms, mask (True keeps a row, False masks it out), `dof`, and output layers.
- If the docstring describes groups whose size equals `dof`, it must state the Reliability rule exactly: NaN when the variance is zero, positive infinity when it is positive. It must not state another outcome.
- Every docstring example must run under the repository's doctest collection. Grouping columns and mask names in an example must belong to the table selected by the example's axis (obs for axis 0, var for axis 1).
- The get API page lists `aggregate`.
- Release notes: the file is `docs/release-notes/1.10.0.md`, in the section headed "the future". Add exactly one bullet to its Features list, matching the existing bullet format. The bullet is required. It must contain a function cross-reference to `aggregate` describing the new function; the PR reference tag used by neighbouring Features bullets, carrying the PR number from the task's PR metadata; and at least one author tag in the form neighbouring bullets use. Each credited contributor in the task's PR metadata (the PR author, and contributors named in its body or commits) gets one author tag, using the names given there. Placeholders such as "TBD" and guessed names are not allowed.

## Reliability
- Only observed group combinations are reported.
- Masked-out rows contribute zero; True rows contribute normally. Masked-out groups are kept with zero sums, counts, mean, and variance. Denominators are full group sizes, including masked rows.
- Constant groups have exactly zero variance by the precision rule, unless their size equals `dof`.
- When a group size equals `dof` (for example a singleton group with the default `dof` of 1), the variance is first computed by the precision rule, then scaled by n / (n - `dof`), which divides by zero. The result is NaN if the precision-rule variance is zero (any constant group, including a singleton), and positive infinity if it is positive (a group with spread). This is identical for dense input, sparse input, and the reference arithmetic. Apply no special case beyond this rule.

## Maintainability
- Code lines in new and modified Python and test modules are at most 88 columns. String and docstring lines are exempt.
- Format code so the repository's ruff-format hook makes no changes: wrap long calls, assertions, and parametrize lists in the formatter's style.
- No unused imports, variables, or helpers remain in new or modified modules.

## Behavioral acceptance criteria
- A default call on AnnData groups observations: result rows are groups, layers are keyed by the requested names, X is absent, obs holds group columns as categoricals, and var equals the source var.
- Grouping over variables (`var` or 1) returns the transpose of the axis-0 result computed on the transposed input: obs equals source obs, var holds groups.
- Mask polarity: True rows contribute to sums, counts, and means; False rows are masked out, contributing zero to sums and counts while still counting toward group size. A mask that is False for every row yields zero sums for every group.
- A mask given by column name and one given by boolean array give identical results. A group whose rows are all masked out appears with zero sums.
- Layer input with axis 1 uses the transposed layer; obsm input with axis 0 keeps the source var; varm input with the default axis matches the transposed result of the equivalent X computation.
- A `layer`, `obsm`, or `varm` given as an empty string raises the key lookup's KeyError rather than aggregating X.
- Dense and sparse (any scipy sparse type) inputs give the same values for all four aggregations on both axes, including NaN for zero-variance groups and positive infinity for nonzero-spread groups whose size equals `dof`.
- Mean and variance match pandas groupby results within absolute tolerance 1e-5. count_nonzero matches the count of nonzero entries. Constant groups give exactly zero variance unless their size equals `dof`, in which case they give NaN.
- Dtypes: with a mask and float32 data, the sum and count_nonzero layers are float32; without a mask, the sum layer is float64 for float32 data.
- For a user-ordered categorical grouping column, the label-table column lists its categories in the user's order (observed values only), not re-sorted by value.
- Datetime grouping columns use the pandas timestamp text form in labels.
- The AnnData result equals applying the public `aggregate` to the same source matrix and combined categorical with the same `func`, `mask`, and `dof`.
- Matrix input returns a mapping with one array per requested name, with rows per category.
- Registration is reachable: the public `aggregate` accepts registration for the dense array type and the scipy sparse base type, and calling it with those inputs uses the matrix implementation without a type check in the public function.
- Multi-column grouping reports only observed combinations, labeled with underscore-joined values.
- Duplicate function names are accepted; unknown names are rejected.
- Each error case in Error handling raises the stated type with the stated message.
- `_resolve_axis` returns a pair of the integer axis and the axis name (for example 0 with `obs`, 1 with `var`), so unpacking yields both values.
- The public export list is sorted, with `aggregate` at its sorted position.
- The 1.10.0 release-notes file contains one new Features bullet for `aggregate` with the PR tag and at least one author tag per credited contributor.

## Test requirements
- Add test module `scanpy/tests/test_aggregated.py`, matching the implementation module name, parametrized over axis, array types, and metrics.
- Reuse shared test helpers: the array-type parametrization `ARRAY_TYPES_MEM` from `scanpy/testing/_pytest/params.py`, and the existing assertion and data helpers under `scanpy/testing`.
- Cover: mask by name and by value give equal results; mask polarity with explicit expected values (a group whose rows are masked False has zero sums, and True rows are included), not only a comparison of the two mask forms; axis by string and by integer give equal results; layer, obsm, and varm entries; the invalid-axis message; pandas comparison at 1e-5; the TypeError for conflicting sources; the axis/source mismatch errors; an empty-string source key raises rather than falling back to X; matrix dispatch; AnnData-to-matrix consistency through the public `aggregate`; the `_resolve_axis` pair return; `_combine_categories` label output, including preserved category order for a user-ordered categorical column; the mask-dependent dtype of sum and count_nonzero; the dof-size variance behavior for dense and sparse input.
- Dof-size cases: for dense and sparse input, a group whose size equals `dof` and whose values are all identical must have NaN variance; a group whose size equals `dof` and whose values differ must have positive infinity variance.
- A group may be asserted as constant only if every one of its rows has identical values in the test data. Any assertion of exactly zero variance uses such a group; a group with random or differing values must not be asserted to have zero variance.
- Locate expected results by group, never by source row position. For AnnData output, select a group by its label in the result's observation index. For matrix output, select a group by its position among the input categorical's categories. Do not index a result by the position of a label in the source grouping values, because result rows equal the number of observed groups, not the number of source rows.
- The repository's signature-convention and doctest checks must pass for the new public function.
