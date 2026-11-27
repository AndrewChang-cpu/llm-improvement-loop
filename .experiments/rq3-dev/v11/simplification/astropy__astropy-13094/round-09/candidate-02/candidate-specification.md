## API contracts
- `WCS.temporal`: time-only copy.
- `WCS.is_temporal`: True when `has_temporal` and `naxis` is 1.
- `WCS.has_temporal`: True when any `wcs.axis_types` value // 1000 is 4.

## Implementation constraints
- Place properties in `astropy/wcs/wcs.py` between `has_spectral` and `has_distortion`.
- Use `self.wcs.axis_types`; `get_axis_types()` raises KeyError for time axes.
- Changelog `docs/changes/wcs/13094.feature.rst`.

## Test requirements
- Remove unused `tab_wcs_2di_f` from `test_time_axis_selection`.
- Add `test_temporal` to `astropy/wcs/tests/test_wcs.py`, skipping below WCSLIB 7.8; set RA---TAN, DEC--TAN, TIME axes with `wcs.set()`.
- Assert `w.has_temporal` and `w.temporal.is_temporal` are True; `w.wcs_pix2world` on [1,2,3], origin 0, column 2 equals `w.temporal.wcs_pix2world` on [3], column 0.
