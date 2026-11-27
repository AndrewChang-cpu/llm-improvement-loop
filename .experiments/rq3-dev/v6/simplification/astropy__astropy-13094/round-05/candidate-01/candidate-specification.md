## API contracts
- `temporal`: read-only, parameterless. Returns `sub` with `WCSSUB_TIME`; docstring "A copy of the current WCS with only the time axes included".
- `is_temporal`: read-only boolean. True when `has_temporal` holds and `naxis` equals 1.
- `has_temporal`: read-only boolean. True when any `self.wcs.axis_types` entry, integer-divided by 1000, equals 4 (CTYPE `TIME` and bare `UT` both count). Unlike `has_celestial`/`has_spectral`, never catches `InconsistentAxisTypesError`.

## Implementation constraints
- Read `self.wcs.axis_types` directly; no CTYPE table, prefix checks, or case folding. Avoid user-overridable `world_axis_physical_types`.
- Insert the three properties, in order, between `has_spectral` and `has_distortion`.
- End the `temporal` return line with `# Defined by C-ext  # noqa: F821`.
- Add no imports or `CHANGES.rst` edits.

## Module architecture
Edit `astropy/wcs/wcs.py`, `astropy/wcs/tests/test_wcs.py`, and add `docs/changes/wcs/13094.feature.rst` announcing temporal properties for the WCSLIB 7.8 TIME axis.

## Test requirements
- Add `test_temporal` after `test_time_axis_selection`, skipped below wcslib 7.8 with reason "TIME axis extraction only works with wcslib 7.8 or later".
- `test_temporal` uses CTYPEs RA---TAN, DEC--TAN, TIME. Assert `has_temporal` is true; after `sub` with `WCSSUB_TIME`, `is_temporal` is true; the axis-3 world value at pixel (1, 2, 3) equals the single-axis `temporal` value at pixel 3 (origin 0).
- Remove unused `tab_wcs_2di_f` parameter from `test_time_axis_selection`.
- No other tests, including `test_utils.py`.
