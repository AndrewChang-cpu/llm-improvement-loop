## API contracts
`temporal`: `WCSSUB_TIME` copy.
`is_temporal`: `has_temporal` and `naxis`=1.
`has_temporal`: true if any `self.wcs.axis_types` entry (not CTYPE) integer-divided by 1000 equals 4; must not catch `InconsistentAxisTypesError`.
## Module architecture
Place `temporal` after `has_spectral` in `astropy/wcs/wcs.py`, keeping `# noqa: F821`; add `docs/changes/wcs/13094.feature.rst`.
## Test requirements
`test_temporal` after `test_time_axis_selection`, skipped below wcslib 7.8; drop unused `tab_wcs_2di_f` parameter.
`test_temporal` (RA---TAN, DEC--TAN, TIME): after `sub` (`WCSSUB_TIME`), checks both; axis-3 world (1, 2, 3) equals `temporal` at pixel 3 (0-based).
