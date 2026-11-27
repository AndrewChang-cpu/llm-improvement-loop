## API contracts
- `WCS.temporal`: copy via `sub` with `WCSSUB_TIME`, docstring "A copy of the WCS with only time axes included".
- `WCS.is_temporal`: True when `has_temporal` holds and `self.naxis` equals 1.
- `WCS.has_temporal`: True when any `self.wcs.axis_types` value, integer-divided by 1000, equals 4.

## Implementation constraints
- Add properties to `astropy/wcs/wcs.py` between `has_spectral` and `has_distortion`.
- Classify time only via `self.wcs.axis_types`; ignore CTYPE, name tables, and APE-14. Avoid `get_axis_types()`, which fails on time axes. No try/except, CTYPE comments, or new imports.
- Changelog `docs/changes/wcs/13094.feature.rst`: "Add ``temporal`` properties for accessing, selecting, and testing TIME axis (WCSLIB 7.8)."

## Test requirements
- `test_time_axis_selection`: remove unused `tab_wcs_2di_f` parameter.
- `test_temporal`: add after `test_time_axis_selection` in `astropy/wcs/tests/test_wcs.py`; skip below WCSLIB 7.8; build a RA---TAN, DEC--TAN, TIME WCS after `wcs.set()`.
- Then assert: `w.has_temporal` and `sub([WCSSUB_TIME]).is_temporal` are True; `w.wcs_pix2world` on pixel [1,2,3], origin 0, column 2 equals `w.temporal.wcs_pix2world` on pixel [3], origin 0, column 0.
