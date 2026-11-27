WCS temporal properties

## API contracts
- `temporal`: read-only. Returns `sub` with `WCSSUB_TIME`, docstring "A copy of the current WCS with only the time axes included".
- `is_temporal`: read-only bool, true when `has_temporal` holds and `naxis` equals 1.
- `has_temporal`: read-only bool, true when any `self.wcs.axis_types` entry, integer-divided by 1000, equals 4 (time axes: CTYPE `TIME`, bare `UT`).
- Unlike `has_celestial`/`has_spectral`, `has_temporal` does not catch `InconsistentAxisTypesError`.

## Implementation constraints
- Read `self.wcs.axis_types` directly; add no Python CTYPE table, prefix checks, or case folding.
- Do not use `world_axis_physical_types`; users can override it.
- In class `WCS`, order temporal, is_temporal, has_temporal between `has_spectral` and `has_distortion`.
- The `temporal` return line ends with `# Defined by C-ext  # noqa: F821`.
- Add no imports; do not edit `CHANGES.rst`.

## Module architecture
`astropy/wcs/wcs.py` (properties), `astropy/wcs/tests/test_wcs.py` (test, signature change), `docs/changes/wcs/13094.feature.rst` (changelog).

## Documentation
- Changelog text, exactly:
  > Add ``temporal`` properties for convenient access of/selection of/testing for
  > the ``TIME`` axis introduced in WCSLIB version 7.8.

## Test requirements
- Add `test_temporal` after `test_time_axis_selection` with the same skip decorator (wcslib below 7.8, module's version constant, reason "TIME axis extraction only works with wcslib 7.8 or later").
- `test_temporal` uses 3-axis CTYPEs RA---TAN, DEC--TAN, TIME and asserts:
  - `has_temporal` is true.
  - After `sub` with `WCSSUB_TIME`, `is_temporal` is true.
  - Axis-3 world value at pixel (1, 2, 3) equals single-axis `temporal` value at pixel 3 (origin 0).
- In `test_time_axis_selection`, remove only the unused `tab_wcs_2di_f` parameter.
- Change no other tests, including `test_utils.py`.
