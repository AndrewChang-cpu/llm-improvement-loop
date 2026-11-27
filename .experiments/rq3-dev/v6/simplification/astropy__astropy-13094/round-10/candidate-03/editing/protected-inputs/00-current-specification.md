## API contracts
- `temporal`: parameterless; returns time-only copy (`WCSSUB_TIME`).
- `is_temporal`: `has_temporal` and `naxis` is 1.
- `has_temporal`: read-only; true when any `self.wcs.axis_types` entry (not CTYPE strings), integer-divided by 1000, equals 4. Does not catch `InconsistentAxisTypesError`.

## Module architecture
- `astropy/wcs/wcs.py`: place `temporal` after `has_spectral`, keeping `# noqa: F821`.
- `astropy/wcs/tests/test_wcs.py`, `docs/changes/wcs/13094.feature.rst`.

## Test requirements
- Add `test_temporal` after `test_time_axis_selection`, skipped below wcslib 7.8; remove unused `tab_wcs_2di_f` parameter from `test_time_axis_selection`.
- `test_temporal` (RA---TAN, DEC--TAN, TIME) checks `has_temporal` and `is_temporal` after `sub` (`WCSSUB_TIME`); axis-3 world at (1, 2, 3) equals `temporal` at pixel 3 (origin 0).
