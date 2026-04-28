# Sentinel-2 Super-Resolution

Minimal repository for the Sentinel-2 super-resolution benchmark materials that are useful to keep under version control.

## Included

- `extract_patches.py`: local helper used to generate comparison patches for the presentation
- `build_pptx.py`: local helper used to build a PowerPoint version of the deck
- `model-comparison.md`: benchmark notes, runbook, and model comparison summary
- `pyproject.toml` and `uv.lock`: Python dependency definitions

## Excluded

- Hosted slide artifacts and export experiments
- PNG assets used by the hosted presentation
- Large raster outputs, datasets, archives, recordings, and other generated binaries

Hosted presentation:

- https://amanbagrecha.com/presentations/sentinel2_super_resolution_2026/

## Notes

- The helper scripts are preserved as-is for local use.
- This repository intentionally does not include the source imagery, generated TIFF outputs, or exported slide bundles.
