WCS temporal properties

## API contracts
- `temporal`: read-only property, no parameters. Returns the `sub` result with `WCSSUB_TIME`. Docstring: "A copy of the current WCS with only the time axes included".
- `is_temporal`: read-only bool property; true when `has_temporal` is true and `naxis` equals 1.
- `has_temporal`: read-only bool property, no parameters. True when any `self.wcs.axis_types` entry, integer-divided by 1000, equals 4 (wcslib time type).
- Time axes are those wcslib classifies (CTYPE `TIME`, wcslib time-system names, including bare `UT`). Do not special-case prefixes, suffixes, or letter case.
- `has_temporal` is true exactly when `temporal` selects at least one axis.
- Unlike `has_celestial` and `has_spectral`, `has_temporal` does not catch `InconsistentAxisTypesError`.

## Implementation constraints
- Read `self.wcs.axis_types` directly. Add no CTYPE tables, string checks, case folding, or imports.
- Do not use `world_axis_physical_types`; it is the user-overridable APE-14 UCD mapping.
- In class `WCS`, place the properties after `has_spectral` and before `has_distortion`, in order: temporal, is_temporal, has_temporal.
- End the `temporal` return line with `# Defined by C-ext  # noqa: F821`.
- Do not edit `CHANGES.rst`.

## Module architecture
- `astropy/wcs/wcs.py`: the three properties.
- `astropy/wcs/tests/test_wcs.py`: new test and one signature change.
- `docs/changes/wcs/13094.feature.rst`: new changelog fragment.

## Documentation
- Create `docs/changes/wcs/13094.feature.rst` with exactly these two lines:
  > Add ``temporal`` properties for convenient access of/selection of/testing for
  > the ``TIME`` axis introduced in WCSLIB version 7.8.

## Test requirements
- Add `test_temporal` directly after `test_time_axis_selection`, with the same skip decorator: skip when wcslib is below 7.8, using the module's existing version constant, reason "TIME axis extraction only works with wcslib 7.8 or later".
- `test_temporal` uses a 3-axis WCS with CTYPEs RA---TAN, DEC--TAN, TIME, and asserts:
  - `has_temporal` is true.
  - After `sub` with `WCSSUB_TIME`, `is_temporal` is true.
  - Axis-3 world value at pixel (1, 2, 3), origin 0, equals the single-axis `temporal` world value at pixel 3, origin 0.
- In `test_time_axis_selection`, remove only the unused `tab_wcs_2di_f` parameter.
- Add no other tests, and none in `astropy/wcs/tests/test_utils.py`.
