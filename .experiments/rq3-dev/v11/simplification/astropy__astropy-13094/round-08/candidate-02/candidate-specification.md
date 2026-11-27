## API contracts
- `WCS.temporal`: time-only copy.
- `WCS.is_temporal`: `has_temporal` and `naxis` equals 1.
- `WCS.has_temporal`: True when any `wcs.axis_types` value, integer-divided by 1000, equals 4.
## Implementation constraints
- Place properties in `astropy/wcs/wcs.py` between `has_spectral` and `has_distortion`.
- Use `self.wcs.axis_types`, not `get_axis_types()`. Avoid try/except and imports.
- Changelog `docs/changes/wcs/13094.feature.rst`: "Add temporal properties for TIME axis access, selection, and testing."
## Test requirements
- Remove unused `tab_wcs_2di_f` parameter from `test_time_axis_selection`; add `test_temporal` after it in `astropy/wcs/tests/test_wcs.py`, skipped below WCSLIB 7.8, using RA---TAN, DEC--TAN, TIME axes.
- Assert `w.has_temporal` and `w.temporal.is_temporal` are True; `w.wcs_pix2world` on [1,2,3], origin 0, column 2 equals `w.temporal.wcs_pix2world` on [3], origin 0, column 0.
