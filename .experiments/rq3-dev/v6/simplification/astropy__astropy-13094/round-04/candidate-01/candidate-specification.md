WCS temporal properties

## API contracts
- `temporal`: read-only, parameterless. Returns `sub` with `WCSSUB_TIME`. Docstring: "A copy of the current WCS with only the time axes included".
- `is_temporal`: read-only bool. True when `has_temporal` holds and `naxis` is 1.
- `has_temporal`: read-only bool. True when any `self.wcs.axis_types` entry, integer-divided by 1000, equals 4 (CTYPEs `TIME` and `UT` qualify). Unlike `has_celestial`/`has_spectral`, never catches `InconsistentAxisTypesError`.

## Implementation constraints
- Read `self.wcs.axis_types`; no CTYPE tables, prefix checks, or case folding. Avoid user-overridable `world_axis_physical_types`.
- In `WCS`, place the three properties between `has_spectral` and `has_distortion`, in listed order.
- End the `temporal` return line with `# Defined by C-ext  # noqa: F821`.
- Add no imports.

## Module architecture
`astropy/wcs/wcs.py` (properties), `astropy/wcs/tests/test_wcs.py` (test), `docs/changes/wcs/13094.feature.rst` (changelog, exact):
> Add ``temporal`` properties for convenient access of/selection of/testing for
> the ``TIME`` axis introduced in WCSLIB version 7.8.

## Test requirements
- Add `test_temporal` after `test_time_axis_selection`, using the same wcslib-below-7.8 skip decorator and reason "TIME axis extraction only works with wcslib 7.8 or later".
- `test_temporal` uses CTYPEs RA---TAN, DEC--TAN, TIME and asserts `has_temporal`, `is_temporal` after `sub` with `WCSSUB_TIME`, and that the axis-3 world value at pixel (1, 2, 3) equals single-axis `temporal` at pixel 3 (origin 0 for both).
- Remove only the unused `tab_wcs_2di_f` parameter from `test_time_axis_selection`; add no other tests.
