## API contracts
- `WCS.temporal`: property; copy of the WCS with only time axes, via `sub` with `WCSSUB_TIME`, same form as `spectral`; docstring "A copy of the current WCS with only the time axes included".
- `WCS.is_temporal`: property, bool; True when `has_temporal` and `self.naxis` equals 1.
- `WCS.has_temporal`: property, bool; True when any `self.wcs.axis_types` value, integer-divided by 1000, equals 4.

## Module architecture
- `astropy/wcs/wcs.py`, class `WCS`: add `temporal`, `is_temporal`, `has_temporal` after `has_spectral`, before `has_distortion`.
- `astropy/wcs/tests/test_wcs.py`: add `test_temporal` after `test_time_axis_selection`.
- Add changelog fragment `docs/changes/wcs/13094.feature.rst`; do not edit `CHANGES.rst`.

## Implementation constraints
- Classify time only via `self.wcs.axis_types`; add no second classifier, CTYPE prefix checks, name tables, or APE-14/wcsapi mappings.
- Do not use `get_axis_types()`; its coordinate-type map lacks key 4, so time axes raise KeyError.
- `has_temporal` and `is_temporal`: no try/except; no comments describing CTYPE encoding.
- No new imports.

## Documentation
- Changelog, two lines, break after "testing for":
  "Add ``temporal`` properties for convenient access of/selection of/testing for"
  "the ``TIME`` axis introduced in WCSLIB version 7.8."

## Test requirements
- `test_time_axis_selection`: remove unused `tab_wcs_2di_f` parameter; body unchanged.
- `test_temporal`: same skip marker and reason as `test_time_axis_selection`.
- `test_temporal`: 3-axis WCS, ctype RA---TAN, DEC--TAN, TIME; call `wcs.set()` before checks.
- `test_temporal` assertions, in order: `has_temporal` on `w` is True; `sub([WCSSUB_TIME])` result's `is_temporal` is True; `wcs_pix2world` with pixel [1, 2, 3], origin 0, column index 2 equals `wcs_pix2world` with pixel [3], origin 0, column index 0 on the `temporal` property of `w`.
- In the equality check, compare against the `temporal` property, not a `sub` result.
