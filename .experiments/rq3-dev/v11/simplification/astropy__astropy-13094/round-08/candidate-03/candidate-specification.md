## API contracts
`WCS.temporal`: time-only copy.
`WCS.is_temporal`: True when `has_temporal` and `naxis` equals 1.
`WCS.has_temporal`: True when any integer-divided-by-1000 `wcs.axis_types` value equals 4.

## Implementation constraints
Place properties in `astropy/wcs/wcs.py` between `has_spectral` and `has_distortion`.
Use `self.wcs.axis_types`; `get_axis_types()` raises KeyError on time axes. No try/except or imports.
Changelog `docs/changes/wcs/13094.feature.rst`: "Add temporal properties for accessing, selecting, and testing TIME axis."

## Test requirements
Remove unused `tab_wcs_2di_f` from `test_time_axis_selection`.
Add `test_temporal` after it in `astropy/wcs/tests/test_wcs.py`; skip below WCSLIB 7.8; set RA---TAN, DEC--TAN, TIME axes via `wcs.set()`.
Assert `w.has_temporal` and `w.temporal.is_temporal` are True; `w.wcs_pix2world` pixel [1,2,3], origin 0, column 2 equals `w.temporal.wcs_pix2world` pixel [3], origin 0, column 0.
