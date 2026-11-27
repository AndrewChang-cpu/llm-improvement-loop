## API contracts

`WCS.temporal`: time-only copy.

`WCS.is_temporal`: `has_temporal` and `naxis`=1.

`WCS.has_temporal`: True if any axis type floor-divided by 1000 is 4.

## Implementation constraints

Place in `astropy/wcs/wcs.py` between `has_spectral` and `has_distortion`.

Use `self.wcs.axis_types`, not `get_axis_types()`.

`docs/changes/wcs/13094.feature.rst`: "Add temporal properties for TIME axis."

## Test requirements

Remove `tab_wcs_2di_f` from `test_time_axis_selection`, `astropy/wcs/tests/test_wcs.py`.

`test_temporal`: skip below WCSLIB 7.8; axes RA---TAN, DEC--TAN, TIME via `wcs.set()`.

Flags True; full-WCS world [1,2,3], origin 0, column 2 equals temporal-WCS column 0 at [3].
