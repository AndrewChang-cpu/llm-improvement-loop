WCS temporal properties

## API contracts
- `temporal`: read-only property, no parameters; returns the `sub` result with the `WCSSUB_TIME` constant. Docstring: "A copy of the current WCS with only the time axes included".
- `is_temporal`: read-only bool property; true when `has_temporal` is true and `naxis` equals 1.
- `has_temporal`: read-only bool property. True when any `self.wcs.axis_types` entry, integer-divided by 1000, equals 4 (wcslib time type).
- Time axes are those wcslib classifies: CTYPE `TIME` and wcslib's time-system names, including bare `UT`. Do not special-case CTYPE prefixes, suffixes, or letter case.
- `has_temporal` must agree with `temporal`: true exactly when `temporal` selects at least one axis.
- Unlike `has_celestial` and `has_spectral`, `has_temporal` does not catch `InconsistentAxisTypesError`.

## Implementation constraints
- Read `self.wcs.axis_types` directly; add no Python CTYPE table, prefix checks, or case folding.
- Do not use `world_axis_physical_types`; it is the user-overridable APE-14 UCD mapping.
- In class `WCS`, place the properties after `has_spectral` and before `has_distortion`, in order: temporal, is_temporal, has_temporal.
- End the `temporal` return line with the comment `# Defined by C-ext  # noqa: F821`.
- Add no imports. Do not edit `CHANGES.rst`.

## Module architecture
- Edit `astropy/wcs/wcs.py` (three properties) and `astropy/wcs/tests/test_wcs.py`; create the changelog fragment below.

## Documentation
- Create `docs/changes/wcs/13094.feature.rst` with exactly these two lines:
  > Add ``temporal`` properties for convenient access of/selection of/testing for
  > the ``TIME`` axis introduced in WCSLIB version 7.8.

## Test requirements
- Add `test_temporal` directly after `test_time_axis_selection` in `astropy/wcs/tests/test_wcs.py`. Give it the same skip decorator as `test_time_axis_selection` (wcslib below 7.8; reason "TIME axis extraction only works with wcslib 7.8 or later").
- `test_temporal`: set up a 3-axis WCS with CTYPEs RA---TAN, DEC--TAN, TIME. Assert `has_temporal` is true. After `sub` with `WCSSUB_TIME`, assert `is_temporal` is true. Assert the axis-3 world value at pixel (1, 2, 3), origin 0, equals the single-axis `temporal` world value at pixel 3, origin 0.
- In `test_time_axis_selection`, remove the unused `tab_wcs_2di_f` parameter; keep the decorator and body.
- Add no other tests, including in `test_utils.py`.
