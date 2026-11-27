## API contracts
- `WCS.temporal`: property returning a copy with only time axes, via `sub` with `WCSSUB_TIME`, like `spectral`. Docstring summary: "A copy of the current WCS with only the time axes included".
- `WCS.is_temporal`: bool; True when `has_temporal` and `self.naxis` equals 1.
- `WCS.has_temporal`: bool; True when any `self.wcs.axis_types` value, integer-divided by 1000, equals 4.

## Module architecture
- `astropy/wcs/wcs.py`: add the three WCS properties after `has_spectral`, before `has_distortion`.
- `astropy/wcs/tests/test_wcs.py`: add `test_temporal` after `test_time_axis_selection`.
- Add changelog fragment `docs/changes/wcs/13094.feature.rst`; leave `CHANGES.rst` untouched.

## Implementation constraints
- Classify time only via `self.wcs.axis_types`, not CTYPE prefixes, name tables, APE-14 or wcsapi mappings.
- Do not use `get_axis_types()`; its map lacks key 4, so time axes raise KeyError.
- No try/except or CTYPE-encoding comments in `has_temporal` or `is_temporal`.
- No new imports.

## Documentation
- Changelog, breaking after "testing for":
  "Add ``temporal`` properties for convenient access of/selection of/testing for"
  "the ``TIME`` axis introduced in WCSLIB version 7.8."

## Test requirements
- `test_time_axis_selection`: remove unused `tab_wcs_2di_f` parameter only.
- `test_temporal`: same skip marker as `test_time_axis_selection` (wcslib below 7.8).
- `test_temporal`: 3-axis WCS (RA---TAN, DEC--TAN, TIME); call `wcs.set()` first.
- Assertions, in order: `w.has_temporal` is True; `sub([WCSSUB_TIME])` result's `is_temporal` is True; `w.wcs_pix2world` with pixel [1, 2, 3], origin 0, column index 2 equals `w.temporal.wcs_pix2world` with pixel [3], origin 0, column index 0. Read `temporal` directly, not via `sub`.
