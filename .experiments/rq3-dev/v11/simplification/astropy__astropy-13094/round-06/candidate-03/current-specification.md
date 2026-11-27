## API contracts
- `WCS.temporal`: time-only copy via `sub` with `WCSSUB_TIME`. Docstring: "A copy of the WCS with only time axes included".
- `WCS.is_temporal`: True when `has_temporal` and `self.naxis` equals 1.
- `WCS.has_temporal`: True when any `self.wcs.axis_types` value, integer-divided by 1000, equals 4.

## Implementation constraints
- Put properties in `astropy/wcs/wcs.py` between `has_spectral` and `has_distortion`.
- Classify time via `self.wcs.axis_types`; ignore CTYPE, name tables, APE-14, wcsapi.
- Avoid `get_axis_types()`: time axes raise KeyError.
- No try/except, CTYPE comments, or imports.
- Changelog `docs/changes/wcs/13094.feature.rst` (not `CHANGES.rst`): "Add ``temporal`` properties for accessing, selecting, and testing TIME axis (WCSLIB 7.8)."

## Test requirements
- `test_time_axis_selection`: remove unused `tab_wcs_2di_f` parameter.
- `test_temporal`: place in `astropy/wcs/tests/test_wcs.py` after `test_time_axis_selection`; skip below WCSLIB 7.8; use a 3-axis WCS (RA---TAN, DEC--TAN, TIME) after `wcs.set()`.
- Assert in order: `w.has_temporal` is True; `sub([WCSSUB_TIME]).is_temporal` is True; `w.wcs_pix2world` on pixel [1,2,3], origin 0, column 2 equals `w.temporal.wcs_pix2world` on pixel [3], origin 0, column 0.
