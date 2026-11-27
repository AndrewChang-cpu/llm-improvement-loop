WCS temporal properties

## API contracts
- `temporal`: read-only property, no parameters; returns the `sub` result with the `WCSSUB_TIME` constant.
- `temporal` docstring: "A copy of the current WCS with only the time axes included".
- `is_temporal`: read-only bool property; true when `has_temporal` is true and `naxis` equals 1.
- `has_temporal`: read-only bool property, no parameters.
- `has_temporal` is true when any `self.wcs.axis_types` entry, integer-divided by 1000, equals 4 (wcslib time type).
- Time axes are those wcslib classifies: CTYPE `TIME` and wcslib's time-system names, including bare `UT`.
- Do not special-case CTYPE prefixes, suffixes, or letter case; wcslib's classification decides.
- `has_temporal` must agree with `temporal`: true exactly when `temporal` selects at least one axis.
- `has_temporal` does not catch `InconsistentAxisTypesError`, unlike `has_celestial` and `has_spectral`.

## Implementation constraints
- Read `self.wcs.axis_types` directly; it is the existing wcsprm classification that `temporal` relies on.
- Do not add a Python table of time CTYPEs, string-prefix checks, or case folding.
- Do not use `world_axis_physical_types`; it is the user-overridable APE-14 UCD mapping.
- Place the three properties in class `WCS` after `has_spectral` and before `has_distortion`, in order: temporal, is_temporal, has_temporal.
- End the `temporal` return line with the comment `# Defined by C-ext  # noqa: F821`.
- Add no imports.
- Do not edit `CHANGES.rst`; the changelog is a towncrier fragment only.

## Module architecture
- `astropy/wcs/wcs.py`: the three properties on class `WCS`.
- `astropy/wcs/tests/test_wcs.py`: new test and one signature change.
- `docs/changes/wcs/13094.feature.rst`: new changelog fragment.

## Documentation
- Create `docs/changes/wcs/13094.feature.rst` with exactly these two lines:
  > Add ``temporal`` properties for convenient access of/selection of/testing for
  > the ``TIME`` axis introduced in WCSLIB version 7.8.

## Test requirements
- Add `test_temporal` to `astropy/wcs/tests/test_wcs.py` directly after `test_time_axis_selection`.
- Decorate `test_temporal` with the same skip as `test_time_axis_selection`: skip when wcslib is below 7.8, using the module's existing version constant; reason "TIME axis extraction only works with wcslib 7.8 or later".
- `test_temporal`: 3-axis WCS with CTYPEs RA---TAN, DEC--TAN, TIME; set the WCS.
- `test_temporal` asserts: `has_temporal` is true; `sub` with `WCSSUB_TIME` then `is_temporal` is true.
- `test_temporal` asserts: axis-3 world value at pixel (1, 2, 3), origin 0, equals the single-axis `temporal` world value at pixel 3, origin 0.
- In `test_time_axis_selection`, remove the unused `tab_wcs_2di_f` parameter; keep the decorator and body.
- Add no other tests; put none in `astropy/wcs/tests/test_utils.py`.
