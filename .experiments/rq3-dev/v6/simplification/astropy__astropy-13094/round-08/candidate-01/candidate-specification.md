## API contracts
- `temporal`: parameterless; returns time-only copy (`WCSSUB_TIME`).
- `is_temporal`: `has_temporal` and `naxis` is 1.
- `has_temporal`: true when any `self.wcs.axis_types` entry, integer-divided by 1000, equals 4. Does not catch `InconsistentAxisTypesError`.

## Implementation constraints
- Use only `self.wcs.axis_types`; no CTYPE tables, string matching, `world_axis_physical_types`.
- Place between `has_spectral` and `has_distortion`.
- `temporal` line keeps `# Defined by C-ext  # noqa: F821`.
- Edit `astropy/wcs/wcs.py`, `astropy/wcs/tests/test_wcs.py`, `docs/changes/wcs/13094.feature.rst`.

## Test requirements
- Add `test_temporal` after `test_time_axis_selection`, skipped below wcslib 7.8.
- `test_temporal` (RA---TAN, DEC--TAN, TIME) checks `has_temporal`; `is_temporal` after `sub(WCSSUB_TIME)`; axis-3 world at (1,2,3) equals single-axis `temporal` at pixel 3 (origin 0).
- Remove unused `tab_wcs_2di_f` parameter from `test_time_axis_selection`.
