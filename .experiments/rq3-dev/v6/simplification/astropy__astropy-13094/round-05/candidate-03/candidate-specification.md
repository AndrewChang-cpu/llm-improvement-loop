## API contracts
- `temporal`: read-only, parameterless. Returns `sub` with `WCSSUB_TIME`. Docstring: "A copy of the current WCS with only the time axes included".
- `is_temporal`: read-only bool. True when `has_temporal` holds and `naxis` equals 1.
- `has_temporal`: read-only bool. True when any `self.wcs.axis_types` entry, integer-divided by 1000, equals 4. Unlike `has_celestial`/`has_spectral`, never catches `InconsistentAxisTypesError`.

## Implementation constraints
- Read `self.wcs.axis_types` directly; no CTYPE table, prefix checks, or case folding. Avoid user-overridable `world_axis_physical_types`.
- Place the three properties between `has_spectral` and `has_distortion`, in order; add no imports.
- Mark the `WCSSUB_TIME` C-extension reference with a noqa F821 comment.

## Module architecture
`astropy/wcs/wcs.py` (properties), `astropy/wcs/tests/test_wcs.py` (test), `docs/changes/wcs/13094.feature.rst` (changelog):
> Add ``temporal`` properties for the WCSLIB 7.8 ``TIME`` axis.

## Test requirements
- Add `test_temporal` after `test_time_axis_selection`, skipped below wcslib 7.8 with reason "TIME axis extraction only works with wcslib 7.8 or later".
- `test_temporal` (CTYPEs RA---TAN, DEC--TAN, TIME) asserts `has_temporal` true; after `sub` with `WCSSUB_TIME`, `is_temporal` true; and axis-3 world value at pixel (1, 2, 3) equals single-axis `temporal` value at pixel 3 (origin 0).
- Remove unused `tab_wcs_2di_f` parameter from `test_time_axis_selection`.
- No other tests, including `test_utils.py`.
