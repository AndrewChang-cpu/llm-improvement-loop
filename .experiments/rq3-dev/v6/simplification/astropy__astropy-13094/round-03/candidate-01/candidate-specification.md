WCS temporal properties

## API contracts
- `temporal`: read-only, no parameters. Returns `sub` with `WCSSUB_TIME`. Docstring: "A copy of the current WCS with only the time axes included".
- `is_temporal`: read-only bool. True when `has_temporal` is true and `naxis` equals 1.
- `has_temporal`: read-only bool. True exactly when `temporal` selects an axis, i.e. any `self.wcs.axis_types` entry, integer-divided by 1000, equals 4.
- Unlike `has_celestial`/`has_spectral`, `has_temporal` does not catch `InconsistentAxisTypesError`.

## Implementation constraints
- Read `self.wcs.axis_types` directly; no CTYPE tables, prefix checks, or case folding.
- Do not use `world_axis_physical_types` (user-overridable).
- In `WCS`, place the properties between `has_spectral` and `has_distortion`, in order: temporal, is_temporal, has_temporal.
- End the `temporal` return line with `# Defined by C-ext  # noqa: F821`.
- Add no imports; leave `CHANGES.rst` untouched.

## Module architecture
`astropy/wcs/wcs.py`, `astropy/wcs/tests/test_wcs.py`, `docs/changes/wcs/13094.feature.rst`.

## Documentation
- Changelog contains exactly these lines:
  > Add ``temporal`` properties for convenient access of/selection of/testing for
  > the ``TIME`` axis introduced in WCSLIB version 7.8.

## Test requirements
- Add `test_temporal` after `test_time_axis_selection` with the same skip decorator: wcslib below 7.8, the module's version constant, reason "TIME axis extraction only works with wcslib 7.8 or later".
- `test_temporal` uses CTYPEs RA---TAN, DEC--TAN, TIME and asserts: `has_temporal` is true; after `sub` with `WCSSUB_TIME`, `is_temporal` is true; axis-3 world value at pixel (1, 2, 3) equals the single-axis `temporal` world value at pixel 3, origin 0 for both.
- Remove only the unused `tab_wcs_2di_f` parameter from `test_time_axis_selection`.
- No other tests, including `test_utils.py`.
