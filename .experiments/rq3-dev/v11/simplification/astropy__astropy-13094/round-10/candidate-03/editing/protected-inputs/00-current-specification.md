## API contracts
- `WCS.temporal`: time-only copy.
- `WCS.is_temporal`: `has_temporal` and `naxis`=1.
- `WCS.has_temporal`: True if any axis type floor-divided by 1000 equals 4.

## Implementation constraints
- Place properties in `astropy/wcs/wcs.py` between `has_spectral` and `has_distortion`.
- Use `self.wcs.axis_types`, no imports; `get_axis_types()` raises KeyError on time axes.
- `docs/changes/wcs/13094.feature.rst`: "Add temporal properties for TIME axis."

## Test requirements
- Remove `tab_wcs_2di_f` from `test_time_axis_selection`; `test_temporal` in `astropy/wcs/tests/test_wcs.py`, skipped below WCSLIB 7.8, RA---TAN, DEC--TAN, TIME axes set by `wcs.set()`.
- Assert flags True; full-WCS world at [1,2,3], origin 0, column 2 equals temporal-WCS world at [3], column 0.
