## API contracts
- `temporal`: read-only. Returns `sub` with `WCSSUB_TIME`. Docstring: "A copy of the current WCS with only the time axes included".
- `is_temporal`: read-only bool. True when `has_temporal` holds and `naxis` is 1.
- `has_temporal`: read-only bool. True when any `self.wcs.axis_types` entry, integer-divided by 1000, equals 4. CTYPEs `TIME` and `UT` are time axes. Unlike `has_celestial`/`has_spectral`, never catches `InconsistentAxisTypesError`.

## Implementation constraints
- Read `self.wcs.axis_types` directly; no CTYPE tables, prefix checks, or case folding. Avoid user-overridable `world_axis_physical_types`.
- Place them in `WCS` between `has_spectral` and `has_distortion`, ordered temporal, is_temporal, has_temporal.
- End the `temporal` return line with `# Defined by C-ext  # noqa: F821`.
- No imports; no `CHANGES.rst` edits.

## Module architecture
Edit `astropy/wcs/wcs.py`, `astropy/wcs/tests/test_wcs.py`; create `docs/changes/wcs/13094.feature.rst` with exactly:
> Add ``temporal`` properties for convenient access of/selection of/testing for
> the ``TIME`` axis introduced in WCSLIB version 7.8.

## Test requirements
- Add `test_temporal` after `test_time_axis_selection`, reusing the skip decorator and reason "TIME axis extraction only works with wcslib 7.8 or later".
- `test_temporal` uses CTYPEs RA---TAN, DEC--TAN, TIME and asserts:
  - `has_temporal` is true.
  - `sub` with `WCSSUB_TIME` makes `is_temporal` true.
  - Axis-3 world value at pixel (1, 2, 3) equals single-axis `temporal` value at pixel 3 (origin 0).
- In `test_time_axis_selection`, remove only the unused `tab_wcs_2di_f` parameter.
- No other tests, including `test_utils.py`.
