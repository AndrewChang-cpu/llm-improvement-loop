## API contracts
- `WCS.temporal`: time-only copy via `sub` with `WCSSUB_TIME`. Docstring: "A copy of the WCS with only time axes".
- `WCS.is_temporal`: True when `has_temporal` and `self.naxis` equals 1.
- `WCS.has_temporal`: True when any `self.wcs.axis_types` entry, integer-divided by 1000, equals 4.

## Module architecture
- `astropy/wcs/wcs.py`: after `has_spectral`, before `has_distortion`.
- `astropy/wcs/tests/test_wcs.py`: `test_temporal` after `test_time_axis_selection`.

## Implementation constraints
- Classify time via `self.wcs.axis_types`, not CTYPE, name tables, APE-14, or wcsapi.
- Avoid `get_axis_types()`; time axes raise KeyError.
- No try/except, CTYPE-encoding comments, or imports.

## Documentation
- Changelog `docs/changes/wcs/13094.feature.rst` (not `CHANGES.rst`): "Add ``temporal`` properties for accessing, selecting, and testing the TIME axis (WCSLIB 7.8)."

## Test requirements
- `test_time_axis_selection`: remove unused `tab_wcs_2di_f` parameter.
- `test_temporal`: skip below WCSLIB 7.8; build a 3-axis WCS (RA---TAN, DEC--TAN, TIME), calling `wcs.set()`.
- Assert in order: `w.has_temporal` True; `sub([WCSSUB_TIME]).is_temporal` True; `w.wcs_pix2world` on pixel [1,2,3], origin 0, column 2 equals `w.temporal.wcs_pix2world` on pixel [3], origin 0, column 0.
