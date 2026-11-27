## API contracts
- `WCS.temporal`: property; copy of the WCS with only time axes, via `sub` with `WCSSUB_TIME`, same form as `spectral`; docstring summary "A copy of the current WCS with only the time axes included".
- `WCS.is_temporal`: property, bool; True when `has_temporal` and the WCS has `naxis` equal to 1; no docstring.
- `WCS.has_temporal`: property, bool; True when any `wcs.axis_types` value, integer-divided by 1000, equals 4; no docstring.
- Time classification comes only from wcslib axis types; do not reclassify CTYPE strings or special-case names.
- Do not use `get_axis_types()`; its coordinate-type map has no entry for 4 and raises KeyError on time axes.

## Module architecture
- `astropy/wcs/wcs.py`, class `WCS`: add `temporal`, `is_temporal`, `has_temporal` after `has_spectral`, before `has_distortion`, in that order.
- `astropy/wcs/tests/test_wcs.py`: add `test_temporal` after `test_time_axis_selection`.
- `docs/changes/wcs/13094.feature.rst`: new changelog fragment.
- Do not edit `CHANGES.rst`.

## Implementation constraints
- Use the existing `wcs.axis_types` mechanism; add no second classifier.
- Do not use CTYPE string prefixes or name tables, APE-14 or wcsapi physical-type mappings, or `get_axis_types`.
- `has_temporal` and `is_temporal`: no try/except; no comments describing CTYPE encoding.
- No new imports.

## Documentation
- Changelog `docs/changes/wcs/13094.feature.rst`, two lines, break after "testing for":
  "Add ``temporal`` properties for convenient access of/selection of/testing for"
  "the ``TIME`` axis introduced in WCSLIB version 7.8."

## Test requirements
- `test_time_axis_selection`: remove unused `tab_wcs_2di_f` parameter; body unchanged.
- `test_temporal`: same skip as `test_time_axis_selection` (wcslib below 7.8; reason "TIME axis extraction only works with wcslib 7.8 or later").
- `test_temporal`: 3-axis WCS, ctype RA---TAN, DEC--TAN, TIME, after `wcs.set()`; asserts `has_temporal` True; `sub([WCSSUB_TIME]).is_temporal` True; `wcs_pix2world([[1, 2, 3]], 0)[0, 2]` equals `temporal.wcs_pix2world([[3]], 0)[0, 0]`.
