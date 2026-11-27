## API contracts
- `temporal`: parameterless; returns time-only copy via `WCSSUB_TIME`.
- `is_temporal`: `has_temporal` and `naxis` is 1.
- `has_temporal`: true when any `self.wcs.axis_types` entry, integer-divided by 1000, equals 4. Unlike `has_celestial`/`has_spectral`, propagates `InconsistentAxisTypesError`.

## Implementation constraints
- Read only `self.wcs.axis_types`; no CTYPE, string matching, or `world_axis_physical_types`.
- Place properties between `has_spectral` and `has_distortion`.
- Keep `temporal`'s `# Defined by C-ext  # noqa: F821`.
- `astropy/wcs/wcs.py`, `astropy/wcs/tests/test_wcs.py`, `docs/changes/wcs/13094.feature.rst`.

## Test requirements
- Add `test_temporal` after `test_time_axis_selection`, skipped below wcslib 7.8.
- `test_temporal` (CTYPEs RA---TAN, DEC--TAN, TIME) checks `has_temporal`; `is_temporal` after `sub` using `WCSSUB_TIME`; axis-3 world (1, 2, 3) equals `temporal` at pixel 3 (0-based).
- Remove unused `tab_wcs_2di_f` parameter from `test_time_axis_selection`.
