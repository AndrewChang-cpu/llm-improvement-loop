## API contracts
- `WCS.temporal`: property returning a copy of the WCS with only time axes, via `sub` with `WCSSUB_TIME`, same form as `spectral`. Docstring summary: "A copy of the current WCS with only the time axes included".
- `WCS.is_temporal`: property, bool; True when `has_temporal` is True and `self.naxis` equals 1.
- `WCS.has_temporal`: property, bool; True when any `self.wcs.axis_types` value, integer-divided by 1000, equals 4.

## Module architecture
- `astropy/wcs/wcs.py`, class `WCS`: add `temporal`, `is_temporal`, `has_temporal` after `has_spectral`, before `has_distortion`, in that order.
- `astropy/wcs/tests/test_wcs.py`: add `test_temporal` after `test_time_axis_selection`.
- Add changelog fragment `docs/changes/wcs/13094.feature.rst`; do not edit `CHANGES.rst`.

## Implementation constraints
- Classify time only through `self.wcs.axis_types`; add no second classifier, CTYPE prefix checks, name tables, or APE-14 or wcsapi mappings.
- Do not use `get_axis_types()`: it has no key 4, so time axes raise KeyError.
- `has_temporal` and `is_temporal`: no try/except and no CTYPE comments. Add no imports.

## Documentation
- Changelog, two lines, breaking after "testing for":
  "Add ``temporal`` properties for convenient access of/selection of/testing for"
  "the ``TIME`` axis introduced in WCSLIB version 7.8."

## Test requirements
- `test_time_axis_selection`: remove unused `tab_wcs_2di_f` parameter; body unchanged.
- `test_temporal`: same skip marker as `test_time_axis_selection` (wcslib 7.8 or later).
- `test_temporal`: build a 3-axis WCS with ctypes RA---TAN, DEC--TAN, TIME; call `wcs.set()` before checks.
- `test_temporal` assertions, in order:
  - `has_temporal` on `w` is True.
  - `sub([WCSSUB_TIME])` result's `is_temporal` is True.
  - `wcs_pix2world` with pixel [1, 2, 3], origin 0, column 2 equals `wcs_pix2world` with pixel [3], origin 0, column 0, on the `temporal` property of `w`.
