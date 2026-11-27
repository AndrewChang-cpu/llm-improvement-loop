## API contracts
- `WCS.temporal`: time-only copy.
- `WCS.is_temporal`: `has_temporal`, `naxis`=1.
- `WCS.has_temporal`: any axis type floor-divided by 1000 equals 4.

## Implementation constraints
- Place properties in `astropy/wcs/wcs.py` between `has_spectral` and `has_distortion`.
- `self.wcs.axis_types`; `get_axis_types()` raises KeyError on time axes.
- `docs/changes/wcs/13094.feature.rst`: "Add temporal properties for TIME axis."

## Test requirements
- Remove `tab_wcs_2di_f` from `test_time_axis_selection`; add `test_temporal` to `astropy/wcs/tests/test_wcs.py`, skipped below WCSLIB 7.8, RA---TAN, DEC--TAN, TIME axes via `wcs.set()`; flags True; full-WCS world [1,2,3], origin 0, column 2 equals temporal-WCS column 0 at [3].
