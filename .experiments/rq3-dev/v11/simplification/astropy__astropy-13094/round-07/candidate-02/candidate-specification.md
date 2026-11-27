## API contracts
- `WCS.temporal`: time-only `sub([WCSSUB_TIME])` copy, docstring "Copy with only time axes".
- `WCS.is_temporal`: True when `has_temporal` and `naxis` is 1.
- `WCS.has_temporal`: True when any `axis_types` value // 1000 equals 4.

## Implementation constraints
- Add properties to `astropy/wcs/wcs.py` between `has_spectral` and `has_distortion`.
- Classify time via `self.wcs.axis_types`, not `get_axis_types()` (KeyError on time axes). No try/except or imports.
- Changelog `docs/changes/wcs/13094.feature.rst`: add `temporal` properties (WCSLIB 7.8).

## Test requirements
- Remove unused `tab_wcs_2di_f` parameter from `test_time_axis_selection`.
- Add `test_temporal` after it in `astropy/wcs/tests/test_wcs.py`, skipped below WCSLIB 7.8, using 3-axis WCS (RA---TAN, DEC--TAN, TIME) from `wcs.set()`.
- Assert `w.has_temporal` and `sub([WCSSUB_TIME]).is_temporal` are True; `w.wcs_pix2world` on pixel [1,2,3], origin 0, column 2 equals `w.temporal.wcs_pix2world` on pixel [3], origin 0, column 0.
