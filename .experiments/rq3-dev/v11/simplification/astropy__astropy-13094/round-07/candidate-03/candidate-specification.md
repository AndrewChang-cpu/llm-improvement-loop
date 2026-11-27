## API contracts
- `WCS.temporal`: time-only copy via `sub([WCSSUB_TIME])`, docstring "A copy of the WCS with only time axes included".
- `WCS.is_temporal`: True when `has_temporal` and `naxis` is 1.
- `WCS.has_temporal`: True when any `axis_types` value integer-divided by 1000 equals 4.

## Implementation constraints
- Place properties in `astropy/wcs/wcs.py` after `has_spectral`.
- Use `axis_types`; `get_axis_types()` raises KeyError on time axes.
- Add changelog fragment `docs/changes/wcs/13094.feature.rst` describing the new temporal properties.

## Test requirements
- Remove unused `tab_wcs_2di_f` parameter from `test_time_axis_selection`.
- Add `test_temporal` after it in `astropy/wcs/tests/test_wcs.py`, skipped below WCSLIB 7.8, using RA---TAN, DEC--TAN, TIME axes after `wcs.set()`.
- Assert `w.has_temporal` and `sub([WCSSUB_TIME]).is_temporal` are True; `w.wcs_pix2world` column 2 at pixel [1,2,3] equals `w.temporal.wcs_pix2world` column 0 at pixel [3]; origin 0.
