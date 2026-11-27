## API contracts
- `temporal`: parameterless; returns `WCSSUB_TIME` copy.
- `is_temporal`: `has_temporal` and `naxis` is 1.
- `has_temporal`: true when any `self.wcs.axis_types` entry, integer-divided by 1000, equals 4. Unlike `has_celestial`, does not catch `InconsistentAxisTypesError`.

## Implementation constraints
- Use `self.wcs.axis_types`, not CTYPE strings or `world_axis_physical_types`.
- Keep `# noqa: F821` on `temporal`.

## Module architecture
- `astropy/wcs/wcs.py` (place after `has_spectral`), `astropy/wcs/tests/test_wcs.py`, `docs/changes/wcs/13094.feature.rst`.

## Test requirements
- Add `test_temporal` after `test_time_axis_selection`, skipped below wcslib 7.8.
- `test_temporal` (RA---TAN, DEC--TAN, TIME) checks flags after `sub`; axis-3 world (1, 2, 3) equals `temporal` pixel 3 (origin 0).
- Remove unused `tab_wcs_2di_f` parameter from `test_time_axis_selection`.
