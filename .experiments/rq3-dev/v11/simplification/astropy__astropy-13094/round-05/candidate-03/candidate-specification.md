## API contracts
- `WCS.temporal`: copy via `sub` with `WCSSUB_TIME`. Docstring: "A copy of the WCS with only time axes included".
- `WCS.is_temporal`: True when `has_temporal` and `self.naxis` equals 1.
- `WCS.has_temporal`: True when any `self.wcs.axis_types` value, integer-divided by 1000, equals 4.

## Implementation constraints
- Place in `astropy/wcs/wcs.py` after `has_spectral`, before `has_distortion`.
- Detect time only via `self.wcs.axis_types`, not CTYPE prefixes, name tables, APE-14, or wcsapi mappings; avoid `get_axis_types()`, which raises KeyError for time axes.
- No try/except, CTYPE-encoding comments, or imports.

## Documentation
- Changelog `docs/changes/wcs/13094.feature.rst`: "Add ``temporal`` properties for access, selection, and testing of ``TIME`` axis (WCSLIB 7.8)." Keep `CHANGES.rst` unchanged.

## Test requirements
- Remove unused `tab_wcs_2di_f` parameter from `test_time_axis_selection`.
- Add `test_temporal` after `test_time_axis_selection`, skipping below WCSLIB 7.8; use RA---TAN, DEC--TAN, TIME; call `wcs.set()` first.
- Assert `w.has_temporal` and `sub([WCSSUB_TIME]).is_temporal` are True; `w.wcs_pix2world` at pixel [1,2,3], origin 0, column 2 equals `w.temporal.wcs_pix2world` at [3], origin 0, column 0.
