## API contracts
`temporal`: time-only copy (`WCSSUB_TIME`).
`is_temporal`: `has_temporal` and `naxis` is 1.
`has_temporal`: read-only; true when any `self.wcs.axis_types` entry (not CTYPE strings) integer-divided by 1000 equals 4; must not catch `InconsistentAxisTypesError`.
## Module architecture
Place `temporal` after `has_spectral` in `astropy/wcs/wcs.py`, keeping `# noqa: F821`.
Add `docs/changes/wcs/13094.feature.rst`.
## Test requirements
Add `test_temporal` after `test_time_axis_selection`, skipped below wcslib 7.8; remove its unused `tab_wcs_2di_f` parameter.
`test_temporal` (RA---TAN, DEC--TAN, TIME): after `sub` (`WCSSUB_TIME`), checks `has_temporal`, `is_temporal`; axis-3 world (1, 2, 3) equals `temporal` at pixel 3 (origin 0).
