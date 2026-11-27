# Grouped aggregation: sc.get.aggregate

## Data model
- The metric set AggType has exactly four names: count_nonzero, mean, sum, var. Each requested name is also the layer key of its result.
- The variance precision threshold is two to the power 43 when the data dtype is float64, otherwise two to the power 21.

## API contracts
- Public function scanpy.get.aggregate, reachable as sc.get.aggregate. It is a single-dispatch function whose base case takes an AnnData.
- Positional parameters in order: adata (AnnData); by (str or collection of str, naming grouping columns); func (one metric name or an iterable of metric names).
- Keyword-only parameters, in order: axis, mask, dof, layer, obsm, varm. Add no other parameters, including no dtype parameter.
- Defaults: axis None, mask None, dof 1, layer None, obsm None, varm None. Returns an AnnData.
- axis accepts 'obs', 0, 'var', 1, or None. None becomes 1 when varm is given, otherwise 0.
- Normalize axis only with the new helper _resolve_axis: 0 or 'obs' give (0, 'obs'); 1 or 'var' give (1, 'var').
- Any other axis value raises ValueError with text: `axis` must be either 0, 1, 'obs', or 'var', was followed by the repr of the value.
- mask is None, a boolean array along the resolved axis, or a column name in adata.obs (axis 0) or adata.var (axis 1). Its validation errors come from the existing _check_mask.
- dof is a non-negative int used only for variance. dof 0 applies no correction.
- A string func is treated as a one-item list. Duplicate names collapse without error. Only requested metrics appear in layers.
- Unknown metric names raise ValueError with text: func {set of unknown names} is not one of ('count_nonzero', 'mean', 'sum', 'var').
- Giving more than one of varm, obsm, layer raises TypeError with text: Please only provide one (or none) of varm, obsm, or layer
- varm with a resolved axis other than 1 raises ValueError: varm can only be used when axis is 1
- obsm with a resolved axis other than 0 raises ValueError: obsm can only be used when axis is 0
- Result AnnData: each requested metric is a layer. X is never set, even for one metric.
- Result obs has one row per group, indexed by group name. Each by column is a pandas categorical with unused categories removed.
- A group name is the group's by-column values joined with underscores, in by order. Groups follow product order of the column categories.
- Result var, before any transpose, is adata.var when axis is 0 and adata.obs when axis is 1, for every source kind including obsm and varm. For axis 1 the whole result is then transposed, so result obs is adata.obs and var holds group names.
- obsm and varm entries are used as plain arrays; add no DataFrame or feature-label handling.
- Private helper _combine_categories in scanpy/get/_aggregated.py: two positional parameters, label_df (pandas DataFrame of the obs or var table) and cols (one column name or a collection of names; a single name is wrapped as a one-item list).
- _combine_categories returns a tuple in this order: first the group Categorical of group names with unused categories removed, then a DataFrame of per-group labels.
- The label DataFrame is indexed by group name, in the Categorical's order, with one categorical column per name in cols.
- Private helper sparse_indicator: first positional parameter named categorical (pandas Categorical); then keyword-only mask and weight, both default None. Returns a scipy coo matrix.
- sparse_indicator with mask only uses mask cast to float32 as the weight. With both mask and weight, the weight is the elementwise product mask times weight.
- sparse_indicator with neither mask nor weight uses ones as float64.
- Array form: the same function is registered for numpy ndarray and scipy.sparse spmatrix. Parameters: data; by (a pandas Categorical whose codes define groups); func; keyword-only mask (boolean array or None) and dof (default 1). Returns a dict from metric name to array.

## Workflows
1. Resolve axis first. A bad axis value raises before any other check.
2. If mask is given, validate it with _check_mask against the resolved axis name, 'obs' or 'var'.
3. If more than one of varm, obsm, layer is given, raise TypeError.
4. Select source data: varm (requires axis 1) or obsm (requires axis 0), used untransposed; otherwise the layer, or X when no layer is given. Transpose only layer and X sources, and only when axis is 1. Never transpose varm or obsm.
5. Form groups from the by columns of the obs table for axis 0 or the var table for axis 1. Groups absent from that table are removed. The mask never removes groups.
6. Compute the requested metrics by dispatching through the public aggregate function on the source data, passing the grouping categorical, func, mask, and dof. Unknown metric names are rejected here, after grouping.
7. Build the AnnData from layers, group labels, and the other annotation table. Transpose when axis is 1.
- Masked rows contribute zero to sums and counts but still count toward group sizes.
- A group whose rows are all masked stays in the result as zeros.
- Mean and variance divide by these full group sizes, masked rows included.

## Compatibility
- The package supports Python 3.9 (requires-python >= 3.9). In the new module, do not pass the strict argument to zip.

## Implementation constraints
- Validate masks only with the existing _check_mask in scanpy/get/get.py. Write no other mask validator.
- Import _resolve_axis from the package utils module and _check_mask from the sibling get module.
- Build group membership only through sparse_indicator, which Aggregate uses, as a sparse coo matrix with one row per group.
- Aggregate class: built from the groups categorical (named groupby), data, and keyword-only mask. Methods: count_nonzero, sum, mean, and mean_var taking dof with default 1, which returns mean and variance.
- count_nonzero is the indicator times the boolean nonzero pattern of the data. Do not densify, so sparse input gives sparse output.
- Convert sum, mean, and squared-data products to dense with anndata's utils.asarray. Plain numpy conversion of sparse products raises ValueError.
- Square data with elementwise power for ndarray and with the sparse power method otherwise, using the helper _power.
- Compute mean only when var is not requested; var yields the same mean.
- Variance is mean of squares minus squared mean. Set it to zero where precision times variance is below squared mean.
- When dof is not 0, multiply variance by group size divided by (group size minus dof).
- Assert dof is non-negative at the start of the variance computation.
- Use ruff format with line length 88. Docstrings use numpy-style Params sections. Every docstring opens with a backslash after the triple quotes, except _combine_categories, whose docstring has none.
- Begin the new module with the future annotations import. Import type-only names under TYPE_CHECKING.

## Module architecture
- scanpy/get/_aggregated.py (new private module): AggType, Aggregate, _power, the aggregate base function, aggregate_array, _combine_categories, sparse_indicator.
- aggregate_array is registered on aggregate for numpy ndarray and scipy.sparse spmatrix.
- scanpy/_utils/__init__.py: append _resolve_axis at the end of the module.
- scanpy/get/__init__.py: delete the two comment lines "# Public" and "# Private" at the top. Import aggregate from ._aggregated before the get import. Add 'aggregate' to __all__ after '_set_obs_rep'.
- docs/api/get.md: add get.aggregate after get.rank_genes_groups_df, in the same format as its neighbors.
- docs/release-notes/1.10.0.md: see Documentation.

## Documentation
- aggregate docstring: summary, Params for every parameter, Returns, and Examples.
- Every doctest line starting with the prompt has its expected output on the following lines.
- Example 1: pbmc3k processed raw as AnnData (2638 by 13714); aggregate by louvain with mean and count_nonzero gives 8 observations and layers mean and count_nonzero.
- Example 2: by louvain and percent_mito_binned (pd.cut into 5 bins) with mean and count_nonzero gives 40 observations.
- The examples note that groups absent from the data are filtered out.
- The docstring states that every metric is written to layers and X is not set. Do not write single-metric results to X.
- Release notes: add this line after the scanpy.pp.pca mask bullet and before the rank_genes_groups bullet:
* New function {func}`scanpy.get.aggregate` which allows grouped aggregations over your data. Useful for pseudobulking! {pr}`2590` {smaller}`Isaac Virshup` {smaller}`Ilan Gold` {smaller}`Jon Bloom`

## Test requirements
- Add scanpy/tests/test_aggregated.py with module-level tests only. Do not edit existing tests.
- Use the existing helpers assert_equal, ARRAY_TYPES_MEM, and the blobs dataset.
- Use the raw AnnData of the pbmc3k_processed dataset in test_aggregate_vs_pandas, test_aggregate_axis, and test_aggregate_incorrect_dim. Import no name that no test uses; ruff F401 is enforced.
- test_mask (axis 0 and 1): mask as a column name and as a boolean array give equal results; group '0' has an all-zero sum.
- test_aggregate_vs_pandas (each ARRAY_TYPES_MEM type and each metric): match a pandas groupby on two columns with absolute tolerance 1e-5.
- test_aggregate_axis: aggregating transposed data with axis 1 and transposing back equals the obs result.
- test_aggregate_entry: X, layer, obsm, and varm inputs of blobs agree for mean, var, and count_nonzero. Compare the varm result transposed.
- test_aggregate_incorrect_dim: axis 'foo' raises ValueError matching "was 'foo'".
- test_aggregate_axis_specification: string and integer axis agree, and the default equals obs.
- test_aggregate_examples: a four-row block matrix with a=[a,a,b,b] and b=[c,d,d,d] gives groups a_c, a_d, b_d, with X unset.
- test_combine_categories: import _combine_categories from scanpy.get._aggregated; parametrize over label columns a=[a,b,c], b=[d,d,f], c=[g,h,h] with four column selections: (a, b) gives a_d, b_d, c_f; (a, b, c) gives a_d_g, b_d_h, c_f_h; (a, c) gives a_g, b_h, c_h; (b, c) gives d_g, d_h, f_h.
- test_combine_categories: assert the returned first value is a categorical with those values, the second value's index equals the group names, and splitting the names on underscores reproduces its per-column labels.
