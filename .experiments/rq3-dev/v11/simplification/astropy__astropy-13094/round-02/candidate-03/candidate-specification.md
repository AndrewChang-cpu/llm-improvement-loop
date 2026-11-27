## API contracts
- `WCS.temporal`: property; copy with only time axes, via `sub` with `WCSSUB_TIME`, like `spectral`.
- `WCS.is_temporal`: bool; True when `has_temporal` and `self.naxis` equals 1.
- `WCS.has_temporal`: bool; True when any `self.wcs.axis_types` value, integer-divided by 1000, equals 4.

## Module architecture
- `astropy/wcs/wcs.py`: add the three properties after `has_spectral`, before `has_distortion`.
- `astropy/wcs/tests/test_wcs.py`: add `test_temporal` after `test_time_axis_selection`.
- Changelog fragment `docs/changes/wcs/13094.feature.rst`; do not edit `CHANGES.rst`.

## Implementation constraints
- Classify time only via `self.wcs.axis_types`, not CTYPE prefixes, name tables, APE-14 or wcsapi mappings.
- Do not use `get_axis_types()`; its coordinate-type map lacks key 4, so time axes raise KeyError.
- `has_temporal` and `is_temporal`: no try/except, no comments about CTYPE encoding.
- No new imports.

## Documentation
- Changelog, two lines, split after "testing for":
  "Add ``temporal`` properties for convenient access of/selection of/testing for"
  "the ``TIME`` axis introduced in WCSLIB version 7.8."

## Test requirements
- `test_time_axis_selection`: remove unused `tab_wcs_2di_f` parameter; body unchanged.
- `test_temporal`: same skip marker as `test_time_axis_selection` (wcslib below 7.8; reason "TIME axis extraction only works with wcslib 7.8 or later").
- `test_temporal`: 3-axis WCS, ctype RA---TAN, DEC--TAN, TIME; call `wcs.set()` first.
- Assertions, in order: `has_temporal` on `w` is True; `sub([WCSSUB_TIME])` result's `is_temporal` is True; `w.wcs_pix2world` with pixel [1, 2, 3], origin 0, column index 2 equals `w.temporal.wcs_pix2world` with pixel [3], origin 0, column index 0. Read `temporal` directly, not via `sub`.
