## API contracts
- `WCS.temporal` property: time-only copy via `sub` with `WCSSUB_TIME`, like `spectral`. Docstring: "A copy of the WCS with only time axes included".
- `WCS.is_temporal`: True when `has_temporal` and `self.naxis` equals 1.
- `WCS.has_temporal`: True when any `self.wcs.axis_types` value, integer-divided by 1000, equals 4.

## Module architecture
- `astropy/wcs/wcs.py`: add after `has_spectral`, before `has_distortion`.
- `astropy/wcs/tests/test_wcs.py`: add `test_temporal` after `test_time_axis_selection`.

## Implementation constraints
- Classify time only via `self.wcs.axis_types`, not CTYPE prefixes, name tables, APE-14, or wcsapi mappings.
- Avoid `get_axis_types()`: time axes raise KeyError.
- No try/except, CTYPE-encoding comments, or imports.

## Documentation
- Changelog `docs/changes/wcs/13094.feature.rst` (keep `CHANGES.rst` unchanged): "Add ``temporal`` properties for convenient access of/selection of/testing for the ``TIME`` axis introduced in WCSLIB version 7.8."

## Test requirements
- `test_time_axis_selection`: remove unused `tab_wcs_2di_f` parameter.
- `test_temporal`: skip below WCSLIB 7.8, like `test_time_axis_selection`; use a 3-axis WCS (RA---TAN, DEC--TAN, TIME), calling `wcs.set()` first.
- Assert in order: `w.has_temporal` is True; `sub([WCSSUB_TIME]).is_temporal` is True; `w.wcs_pix2world` on pixel [1,2,3], origin 0, column 2 equals `w.temporal.wcs_pix2world` on pixel [3], origin 0, column 0.
