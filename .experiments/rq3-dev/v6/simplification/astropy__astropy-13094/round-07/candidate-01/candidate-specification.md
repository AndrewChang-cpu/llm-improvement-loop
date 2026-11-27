## API contracts
- `temporal`: parameterless; returns time-only copy via `WCSSUB_TIME`.
- `is_temporal`: `has_temporal` and `naxis` is 1.
- `has_temporal`: read-only; true when any `self.wcs.axis_types` entry, integer-divided by 1000, equals 4. Unlike `has_celestial`/`has_spectral`, does not catch `InconsistentAxisTypesError`.

## Implementation constraints
- Read `self.wcs.axis_types` only; no CTYPE tables, string matching, or `world_axis_physical_types`.
- Place properties between `has_spectral` and `has_distortion`.
- `temporal` line keeps `# Defined by C-ext  # noqa: F821`.

## Module architecture
- `astropy/wcs/wcs.py`, `astropy/wcs/tests/test_wcs.py`, changelog `docs/changes/wcs/13094.feature.rst`.

## Test requirements
- Add `test_temporal` after `test_time_axis_selection`, skipped below wcslib 7.8.
- `test_temporal` (CTYPEs RA---TAN, DEC--TAN, TIME) checks `has_temporal`, `is_temporal` after `sub` with `WCSSUB_TIME`, and axis-3 world at (1, 2, 3) equals single-axis `temporal` at pixel 3 (origin 0).
- Remove unused `tab_wcs_2di_f` parameter from `test_time_axis_selection`.
