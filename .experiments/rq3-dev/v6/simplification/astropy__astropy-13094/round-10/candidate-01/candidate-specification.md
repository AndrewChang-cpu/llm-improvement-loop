## API contracts
- `temporal` in `astropy/wcs/wcs.py` after `has_spectral`, keeping `# noqa: F821`: parameterless; returns time-only copy (`WCSSUB_TIME`).
- `is_temporal`: `has_temporal` and `naxis` is 1.
- `has_temporal`: read-only; true when any `self.wcs.axis_types` entry (not CTYPE), integer-divided by 1000, equals 4. `InconsistentAxisTypesError` propagates.

## Documentation
- Add `docs/changes/wcs/13094.feature.rst`.

## Test requirements
- Add `test_temporal`, skipped below wcslib 7.8; remove `tab_wcs_2di_f` parameter from `test_time_axis_selection`.
- Test (RA---TAN, DEC--TAN, TIME): after `sub` (`WCSSUB_TIME`), checks `has_temporal` and `is_temporal`; axis-3 world (1, 2, 3) equals `temporal` at pixel 3 (origin 0).
