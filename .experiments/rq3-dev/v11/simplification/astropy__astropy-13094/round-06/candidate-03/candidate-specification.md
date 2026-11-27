## API contracts
- `WCS.temporal`: time-only copy via `sub([WCSSUB_TIME])`. Docstring: "A copy of the WCS with only time axes included".
- `WCS.is_temporal`: True when `has_temporal` and `self.naxis` equals 1.
- `WCS.has_temporal`: True when any `self.wcs.axis_types` value, integer-divided by 1000, equals 4.

## Implementation constraints
- Place properties in `astropy/wcs/wcs.py` between `has_spectral` and `has_distortion`.
- Classify time via `self.wcs.axis_types`; avoid `get_axis_types()` (KeyError for time axes). No try/except or imports.
- Changelog `docs/changes/wcs/13094.feature.rst`: "Add ``temporal`` properties for accessing, selecting, and testing TIME axis (WCSLIB 7.8)."

## Test requirements
- `test_time_axis_selection`: remove unused `tab_wcs_2di_f` parameter.
- Add `test_temporal` after `test_time_axis_selection` in `astropy/wcs/tests/test_wcs.py`; skip below WCSLIB 7.8; use 3-axis WCS (RA---TAN, DEC--TAN, TIME) after `wcs.set()`.
- Assert: `w.has_temporal` is True; `sub([WCSSUB_TIME]).is_temporal` is True; `w.wcs_pix2world` on pixel [1,2,3], origin 0, column 2 equals `w.temporal.wcs_pix2world` on pixel [3], origin 0, column 0.
