## API contracts
- `WCS.temporal`: property returning time-only copy via `sub` with `WCSSUB_TIME`. Docstring: "A copy of the current WCS with only the time axes included".
- `WCS.is_temporal`: True when `has_temporal` and `self.naxis` equals 1.
- `WCS.has_temporal`: True when any `self.wcs.axis_types` value, integer-divided by 1000, equals 4.

## Module architecture
- `astropy/wcs/wcs.py`: add properties after `has_spectral`, before `has_distortion`.
- `astropy/wcs/tests/test_wcs.py`: add `test_temporal` after `test_time_axis_selection`.
- Fragment `docs/changes/wcs/13094.feature.rst` (not `CHANGES.rst`): "Add ``temporal`` properties for convenient access of/selection of/testing for" + "the ``TIME`` axis introduced in WCSLIB version 7.8."

## Implementation constraints
- Classify time only through `self.wcs.axis_types`, not CTYPE prefixes, name tables, APE-14, or wcsapi mappings.
- Avoid `get_axis_types()`; its map lacks key 4, so time axes raise KeyError.
- New checks avoid try/except, CTYPE-encoding comments, and imports.

## Test requirements
- `test_time_axis_selection`: remove unused `tab_wcs_2di_f` parameter.
- `test_temporal`: skip below WCSLIB 7.8; use 3-axis WCS (RA---TAN, DEC--TAN, TIME), calling `wcs.set()`.
- Assertions: `w.has_temporal` True; `sub([WCSSUB_TIME]).is_temporal` True; `w.wcs_pix2world` with pixel [1, 2, 3], origin 0, column 2 equals `w.temporal.wcs_pix2world` with pixel [3], origin 0, column 0.
