## API contracts
- `WCS.temporal`: copy with only time axes, via `sub` with `WCSSUB_TIME`, like `spectral`. Docstring summary matches `spectral`.
- `WCS.is_temporal`: bool; `has_temporal` and `self.naxis` equals 1.
- `WCS.has_temporal`: bool; True when any `self.wcs.axis_types` value, integer-divided by 1000, equals 4.

## Module architecture
- `astropy/wcs/wcs.py`: add properties after `has_spectral`.
- `astropy/wcs/tests/test_wcs.py`: add `test_temporal` after `test_time_axis_selection`.
- Add `docs/changes/wcs/13094.feature.rst`; leave `CHANGES.rst` unchanged.

## Implementation constraints
- Classify time only from `self.wcs.axis_types`, not CTYPE prefixes or other mappings.
- Do not use `get_axis_types()`; its map lacks key 4, so time axes raise KeyError.
- No try/except or CTYPE comments in `has_temporal` or `is_temporal`; no new imports.

## Documentation
- Changelog text, split after "testing for": "Add ``temporal`` properties for convenient access of/selection of/testing for" "the ``TIME`` axis introduced in WCSLIB version 7.8."

## Test requirements
- `test_time_axis_selection`: remove unused `tab_wcs_2di_f` parameter.
- `test_temporal`: same skip marker as `test_time_axis_selection` (wcslib below 7.8). Build a 3-axis WCS (RA---TAN, DEC--TAN, TIME); call `wcs.set()` first.
- Assertions: `has_temporal` is True; `sub([WCSSUB_TIME])` result's `is_temporal` is True; full `wcs_pix2world` with pixel [1, 2, 3], origin 0, column 2 equals `temporal.wcs_pix2world` with pixel [3], origin 0, column 0. Use `temporal` directly, not via `sub`.
