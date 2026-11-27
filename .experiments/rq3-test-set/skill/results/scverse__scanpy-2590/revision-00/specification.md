(feat): Aggregation via group-by in `sc.get`

<!--
Thanks for opening a PR to scanpy!
Please be sure to follow the guidelines in our contribution guide (https://scanpy.readthedocs.io/en/latest/dev/index.html) to familiarize yourself with our workflow and speed up review.
-->
Modified (for `scanpy`) version of https://github.com/scverse/anndata/pull/564.  Fixes https://github.com/scverse/anndata/issues/556

Big points of change:
1. No more tuple-indices and related functionality (i.e., scoring pairwise)
2. Allow for `obs` and `var` group-by +`varm`, `obsm`, `layers` as options for data to aggregate
3. Output is `AnnData` object instead of `DataFrame`
4. `scanpy`-style public API

## TODO (by @ivirshup):

Necessary:

- [x] Docs
- [x] Aggregate along other axis
- [x] Keep grouping cols in result
- [x] Reconsider API for non-anndata version (maybe return a dict of arrays?)
- [ ] Decide on naming convention for `"nonzero"` variations, should this be `"nonzero_count"` so it's a little like `"nanmean"`

Optional, can do later:

- [ ] Weighted (although.... Idk, maybe can skip. Does "weights" affect "count_nonzero"?)
- [ ] Option for keeping around unseen groups, probably needs `fill_value` argument for those values
- [x] Support for `obsm`, `varm`
- [ ] Directly pass Series to groupby
- [ ] More aggregation functions (mean_nonzero, min, max, std, `nan*` variations)
- [ ] Mask argument
- [ ] Dask support
