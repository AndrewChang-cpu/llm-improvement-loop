## API contracts
- `WCS.temporal`: time-only copy via `sub([WCSSUB_TIME])`. Docstring: "A copy of the current WCS with only the time axes included".
- `WCS.is_temporal`: True when `has_temporal` and `naxis` equals 1.
- `WCS.has_temporal`: True when any `wcs.axis_types` value, integer-divided by 1000, equals 4.

## Module architecture
- `astropy/wcs/wcs.py`: add properties after `has_spectral`.
- `astropy/wcs/tests/test_wcs.py`: add `test_temporal` after `test_time_axis_selection`.
- Fragment `docs/changes/wcs/13094.feature.rst`: "Add ``temporal`` properties for convenient access of/selection of/testing for the ``TIME`` axis introduced in WCSLIB version 7.8." Skip `CHANGES.rst`.

## Implementation constraints
- Classify time only via `self.wcs.axis_types`, not CTYPE prefixes, name tables, APE-14, or wcsapi mappings.
- Avoid `get_axis_types()`: its map lacks key 4, so time axes raise KeyError.
- No try/except, CTYPE-encoding comments, or new imports.

## Test requirements
- `test_time_axis_selection`: drop unused `tab_wcs_2di_f` parameter.
- `test_temporal`: skip below WCSLIB 7.8 like `test_time_axis_selection`; use a 3-axis WCS (RA---TAN, DEC--TAN, TIME), calling `wcs.set()`.
- Assert in order: `w.has_temporal` is True; `is_temporal` is True on `sub([WCSSUB_TIME])`; `w.wcs_pix2world` on pixel [1, 2, 3], origin 0, column 2 equals `w.temporal` on pixel [3], origin 0, column 0.
