WCS temporal properties

## API contracts
- `temporal`: read-only, no parameters. Returns the `sub` result with `WCSSUB_TIME`. Docstring: "A copy of the current WCS with only the time axes included".
- `is_temporal`: read-only bool. True when `has_temporal` is true and `naxis` equals 1.
- `has_temporal`: read-only bool. True when any `self.wcs.axis_types` entry, integer-divided by 1000, equals 4 (wcslib time type).
- Time axes are those wcslib classifies: CTYPE `TIME` and wcslib's time-system names, including bare `UT`.
- `has_temporal` is true exactly when `temporal` selects at least one axis.
- Unlike `has_celestial` and `has_spectral`, `has_temporal` does not catch `InconsistentAxisTypesError`.

## Implementation constraints
- Read `self.wcs.axis_types` directly. Add no Python CTYPE table, prefix checks, or case folding; wcslib decides.
- Do not use `world_axis_physical_types`, the user-overridable APE-14 mapping.
- In class `WCS`, place the properties after `has_spectral`, before `has_distortion`, in order: temporal, is_temporal, has_temporal.
- End the `temporal` return line with `# Defined by C-ext  # noqa: F821`.
- Add no imports. Do not edit `CHANGES.rst`.

## Module architecture
- `astropy/wcs/wcs.py`: the three properties.
- `astropy/wcs/tests/test_wcs.py`: new test and one signature change.
- `docs/changes/wcs/13094.feature.rst`: new changelog fragment.

## Documentation
- Create `docs/changes/wcs/13094.feature.rst` with exactly these lines:
  > Add ``temporal`` properties for convenient access of/selection of/testing for
  > the ``TIME`` axis introduced in WCSLIB version 7.8.

## Test requirements
- Add `test_temporal` directly after `test_time_axis_selection`, with the same skip decorator (wcslib below 7.8, module's existing version constant, reason "TIME axis extraction only works with wcslib 7.8 or later").
- `test_temporal` uses a 3-axis WCS with CTYPEs RA---TAN, DEC--TAN, TIME, and asserts:
  - `has_temporal` is true.
  - After `sub` with `WCSSUB_TIME`, `is_temporal` is true.
  - Axis-3 world value at pixel (1, 2, 3), origin 0, equals the single-axis `temporal` world value at pixel 3, origin 0.
- In `test_time_axis_selection`, remove the unused `tab_wcs_2di_f` parameter; keep decorator and body.
- Add no other tests, including in `test_utils.py`.
