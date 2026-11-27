## API contracts
- `temporal`: read-only. Returns a time-only WCS copy.
- `is_temporal`: read-only bool. True when `has_temporal` holds and `naxis` equals 1.
- `has_temporal`: read-only bool. True when any `self.wcs.axis_types` entry, integer-divided by 1000, equals 4. Never catches `InconsistentAxisTypesError`, unlike `has_celestial`/`has_spectral`.

## Implementation constraints
- Read `self.wcs.axis_types` directly; no CTYPE tables, prefixes, or case folding. Avoid `world_axis_physical_types` (user-overridable).
- Insert them in order between `has_spectral` and `has_distortion`.
- End the `temporal` return with `# Defined by C-ext  # noqa: F821`.
- Add no imports.

## Module architecture
`astropy/wcs/wcs.py`, `astropy/wcs/tests/test_wcs.py`, `docs/changes/wcs/13094.feature.rst`:
> Add ``temporal`` properties for WCSLIB 7.8 ``TIME`` axis.

## Test requirements
- Add `test_temporal` after `test_time_axis_selection`, skipped below wcslib 7.8 with reason "TIME axis extraction only works with wcslib 7.8 or later".
- `test_temporal` uses CTYPEs RA---TAN, DEC--TAN, TIME; asserts `has_temporal`; after `sub(WCSSUB_TIME)`, asserts `is_temporal`; axis-3 world value at pixel (1, 2, 3) equals single-axis `temporal` value at pixel 3 (origin 0).
- Remove unused `tab_wcs_2di_f` parameter from `test_time_axis_selection`.
