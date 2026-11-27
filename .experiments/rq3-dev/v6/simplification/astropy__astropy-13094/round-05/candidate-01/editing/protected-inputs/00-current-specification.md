## API contracts
- `temporal`: read-only, parameterless. Returns `sub` with `WCSSUB_TIME`; docstring "A copy of the current WCS with only the time axes included".
- `is_temporal`: read-only bool. True when `has_temporal` holds and `naxis` equals 1.
- `has_temporal`: read-only bool. True when any `self.wcs.axis_types` entry, integer-divided by 1000, equals 4 (CTYPE `TIME` and bare `UT` are time axes). Unlike `has_celestial`/`has_spectral`, never catches `InconsistentAxisTypesError`.

## Implementation constraints
- Read `self.wcs.axis_types` directly; add no CTYPE table, prefix checks, or case folding. Avoid `world_axis_physical_types` (user-overridable).
- Place temporal, is_temporal, has_temporal between `has_spectral` and `has_distortion`, in that order.
- End the `temporal` return line with `# Defined by C-ext  # noqa: F821`.
- Add no imports or `CHANGES.rst` edits.

## Module architecture
`astropy/wcs/wcs.py` (properties), `astropy/wcs/tests/test_wcs.py` (test), `docs/changes/wcs/13094.feature.rst` (changelog):
> Add ``temporal`` properties for convenient access of/selection of/testing for
> the ``TIME`` axis introduced in WCSLIB version 7.8.

## Test requirements
- Add `test_temporal` after `test_time_axis_selection`, skipped below wcslib 7.8 with reason "TIME axis extraction only works with wcslib 7.8 or later".
- `test_temporal` uses CTYPEs RA---TAN, DEC--TAN, TIME and asserts: `has_temporal` true; after `sub` with `WCSSUB_TIME`, `is_temporal` true; axis-3 world value at pixel (1, 2, 3) equals single-axis `temporal` value at pixel 3 (origin 0).
- Remove unused `tab_wcs_2di_f` parameter from `test_time_axis_selection`.
- No other tests, including `test_utils.py`.
