## API contracts
- `temporal`: returns time-only copy.
- `is_temporal`: `has_temporal` and `naxis` is 1.
- `has_temporal`: true if any `self.wcs.axis_types` entry // 1000 is 4. No exception handling.

## Implementation constraints
- Use only `self.wcs.axis_types`, not CTYPE tables or string matching.
- Place after `has_spectral`; keep `# noqa: F821` on `temporal`.

## Module architecture
- Edit `astropy/wcs/wcs.py`, `astropy/wcs/tests/test_wcs.py`, `docs/changes/wcs/13094.feature.rst`.

## Test requirements
- Add `test_temporal` after `test_time_axis_selection`, skipped below wcslib 7.8.
- `test_temporal` (RA---TAN, DEC--TAN, TIME) checks `has_temporal`, `is_temporal` after `sub` (`WCSSUB_TIME`); axis-3 world (1, 2, 3) equals `temporal` pixel 3 (origin 0).
- Remove unused `tab_wcs_2di_f` parameter.
