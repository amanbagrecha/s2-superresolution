# Sentinel-2 SR Model Comparison

Shared comparison AOI for the main benchmarks:

- Location: Riyadh
- Source scene: `S2A_MSIL2A_20241016T072901_R049_T38RPN_20241016T104047`
- Input area: centered `512 x 512` LR crop
- Ground size: `5.12 km x 5.12 km`
- Input pixel size: `10 m`

Notes:

- Runtime, CPU RSS, and GPU memory are from reruns in this workspace.
- GPU memory is approximate peak delta from `nvidia-smi` polling.
- `L1BSR` CPU RSS is undercounted because inference is launched via a child process.
- `WorldStrat` is exploratory only and not directly comparable to the shared-AOI runs.

## Executive Summary

| Question | Answer |
|---|---|
| Fastest clean `10 m -> 2.5 m` model on the shared AOI | `SEN2SRLite RGBN x4` |
| Lowest-effort operational path | `EvoLand wsx4_spatrad` via direct ONNX wrapper |
| Best true multi-image model currently working here | `Satlas 8-image ESRGAN` |
| Heaviest model | `DiffFuSR RGB checkpoint` |
| Most modern diffusion-based geospatial path | `OpenSR LDSR-S2` |
| Best if you only need `5 m` | `L1BSR` |
| Not yet ready as a trustworthy benchmark result | `WorldStrat` exploratory wrapper |

Short recommendations:

- Use `SEN2SRLite` if you want a strong default baseline that is fast and easy to rerun.
- Use `OpenSR` if you want a diffusion-based demo with geospatial tiling already thought through.
- Use `EvoLand` if you want a simple deployable ONNX path.
- Use `Satlas` if you specifically want multi-date RGB super-resolution.
- Use `DiffFuSR` only if you are willing to spend more effort on checkpoint/layout plumbing and potentially full multispectral fusion later.

## Main Comparison

| Model | Rank / fit | Input count | Input bands used | Input format used here | Runtime | Peak CPU RSS | Peak GPU delta | Output resolution | Output size | Status | Main notes |
|---|---|---:|---|---|---:|---:|---:|---|---|---|---|
| SEN2SRLite RGBN x4 | Best quality-for-speed | 1 | `B04,B03,B02,B08` | GeoTIFF | `9.1 s` | `1.12 GB` | `0.44 GB` | `2.5 m` | `2048x2048`, 4-band | Working | Fastest clean `10 m -> 2.5 m` 4-band run in this workspace. |
| DiffFuSR RGB checkpoint | Best diffusion RGB, highest memory | 1 | `B04,B03,B02` | GeoTIFF | `83.2 s` | `4.03 GB` | `9.75 GB` | `2.5 m` | `2048x2048`, RGB | Working | Heavy GPU user; current working path is RGB only, not full 12-band fusion. |
| Satlas 8-image ESRGAN | Best time-series model | 8 | `B04,B03,B02` across 8 dates | Stacked PNG grid | `34.8 s` infer, `39.0 s` end-to-end | `1.03 GB` infer | `0.59 GB` infer | `2.5 m` | `2048x2048`, RGB | Working | True multi-image model; needs stacked PNG preprocessing and output georeferencing. |
| OpenSR LDSR-S2 | Best modern 4-band diffusion | 1 | `B04,B03,B02,B08` | GeoTIFF | `136.8 s` | `2.47 GB` | `4.25 GB` | `2.5 m` | `2048x2048`, 4-band | Working | Needed low-memory wrapper; slowest among the shared-AOI 4-band models. |
| EvoLand `wsx4_spatrad` | Easiest operational ONNX path | 1 | input `B04,B03,B02,B08`, model reordered to `B02,B03,B04,B08` | GeoTIFF | `29.6 s` | `1.76 GB` | `0 GB` | `2.5 m` | `2048x2048`, 4-band | Working | Good deployment option; current path uses direct ONNX, not stock CLI. |
| L1BSR | Best lightweight 5 m option | 1 | input `B04,B03,B02,B08`, repo expects `B02,B03,B04,B08` | GeoTIFF | `9.0 s` | undercounted | `1.20 GB` | `5 m` | `1024x1024`, 4-band | Working | Fast, but solves a somewhat different L1B-style registration/SR problem. |

## Exploratory / Not Directly Comparable

| Model | Input count | Input bands used | Runtime | Peak CPU RSS | Peak GPU delta | Output | Status | Why not directly comparable |
|---|---:|---|---:|---:|---:|---|---|---|
| WorldStrat pretrained checkpoint | 8 | padded 12-band stack from `B02,B03,B04,B05,B06,B07,B08,B8A,B11,B12` plus zero-filled missing bands | `14.2 s` | `1.06 GB` | `0.84 GB` | `156x156`, RGB | Exploratory only | Released checkpoint is tightly tied to native dataset patching; current wrapper is a smoke test, not a validated SR pipeline. |

## Inputs Used Per Model

| Model | Single image or series | Exact workspace input |
|---|---|---|
| OpenSR LDSR-S2 | Single image | `data/derived/common_aoi/riyadh512/rgbn_10m_512.tif` |
| SEN2SRLite RGBN x4 | Single image | `data/derived/common_aoi/riyadh512/rgbn_10m_512.tif` |
| EvoLand `wsx4_spatrad` | Single image | `data/derived/common_aoi/riyadh512/rgbn_10m_512.tif` |
| L1BSR | Single image | `data/derived/common_aoi/riyadh512/rgbn_10m_512.tif` |
| DiffFuSR RGB checkpoint | Single image | `data/derived/common_aoi/riyadh512/rgbn_10m_512.tif` |
| Satlas 8-image ESRGAN | Series | `data/derived/satlas_grid/input/riyadh512/*.png` generated from first 8 Riyadh scenes over the same AOI |
| WorldStrat | Series | first 8 scenes from `data/manifests/riyadh_s2_selected.json`, cropped from `multispectral_10m.tif` |

## Practical Failure Modes / Preferences

| Model | Likes | Common failure / caveat |
|---|---|---|
| OpenSR LDSR-S2 | GPU, georeferenced 4-band RGBN, low batch size | Stock settings OOM on smaller GPUs; needed custom low-memory wrapper. |
| SEN2SRLite RGBN x4 | Correct RGBN order, reflectance scaled to `0..1` | Needed extra `matplotlib` dependency in env. |
| EvoLand `wsx4_spatrad` | Direct ONNX inference, tiled execution | Stock CLI expects Theia/L1C-style product structure. |
| L1BSR | 4-band input reordered to `B02,B03,B04,B08` | Domain mismatch if using L2A instead of intended L1B-style inputs. |
| DiffFuSR RGB checkpoint | Large GPU memory budget, repo-specific checkpoint/config wiring | Checkpoint loading broke with newer PyTorch/Lightning defaults; needed manual checkpoint loading. |
| Satlas 8-image ESRGAN | Exactly 8 RGB frames, stacked PNG layout, repo-era package versions | Requires preprocessing into stacked PNGs; default inference is not geospatial, output must be georeferenced manually. |
| WorldStrat | Native dataset patch regime | Current adaptation is exploratory only; not trustworthy as a direct benchmark result. |

## Setup And Runbook

This section is the practical rerun guide: where data or weights came from, what setup was needed, what broke, what was changed, and what command path actually worked.

### Shared Data Download

| Item | Value |
|---|---|
| Source imagery | Microsoft Planetary Computer |
| Collection | `sentinel-2-l2a` |
| API endpoint | `https://planetarycomputer.microsoft.com/api/stac/v1` |
| Download script | `scripts/prepare_riyadh_s2_dataset.py` |
| Main query method | STAC search via `pystac-client` + `planetary-computer` signing |
| Location used | Riyadh, centered near `46.6753, 24.7136` |
| Selection rule | low cloud cover, spaced dates |
| Products created | `rgbn_10m.tif`, `multispectral_10m.tif`, `scl_10m.tif` |

Shared download command used:

```bash
UV_PROJECT_ENVIRONMENT=/workspace/envs/pc-download uv run \
  python scripts/prepare_riyadh_s2_dataset.py \
  --count 10 \
  --max-cloud 5 \
  --min-days-separation 10 \
  --chip-size 1024 \
  --download
```

### OpenSR LDSR-S2

| Item | Value |
|---|---|
| Repo / package source | `opensr-model`, `opensr-utils` from PyPI |
| Weights source | auto-downloaded by package from OpenSR-hosted config/checkpoint references |
| Setup env | `envs/opensr-cu126` |
| Input used | single `rgbn_10m_512.tif` |
| Bands used | `B04,B03,B02,B08` |
| Output | 4-band `2.5 m` GeoTIFF |
| Main run path | custom wrapper `scripts/run_opensr_lowmem.py` |

Setup:

```bash
uv venv /workspace/envs/opensr-cu126 --python 3.12
uv pip install --python /workspace/envs/opensr-cu126/bin/python --torch-backend cu126 opensr-model opensr-utils
```

What broke:

- default install resolved `torch+cu130`, which could not use this machine's driver
- stock `opensr-run` settings OOMed on the P100
- package assumed a larger-memory batch setup than this GPU could handle

Changes made:

- rebuilt env with `--torch-backend cu126`
- wrote `scripts/run_opensr_lowmem.py`
- forced:
  - `batch_size=1`
  - `num_workers=0`
  - cleanup of temp state between retries
- preserved band descriptions in output

Command path used:

```bash
/workspace/envs/opensr-cu126/bin/python \
  /workspace/scripts/run_opensr_lowmem.py \
  /workspace/data/derived/common_aoi/riyadh512/rgbn_10m_512.tif \
  --device cuda \
  --batch-size 1 \
  --num-workers 0 \
  --clean
```

### SEN2SRLite RGBN x4

| Item | Value |
|---|---|
| Repo / package source | `sen2sr` from PyPI, `cubo` from GitHub, `mlstac` from PyPI |
| Weights source | Hugging Face via `mlstac` model URLs |
| Setup env | `envs/sen2sr-cu126` |
| Input used | single `rgbn_10m_512.tif` |
| Bands used | `B04,B03,B02,B08` |
| Output | 4-band `2.5 m` GeoTIFF |
| Main run path | custom wrapper `scripts/run_sen2sr.py` |

Setup:

```bash
uv venv /workspace/envs/sen2sr-cu126 --python 3.11
uv pip install --python /workspace/envs/sen2sr-cu126/bin/python --torch-backend cu126 sen2sr mlstac matplotlib git+https://github.com/ESDS-Leipzig/cubo.git
```

What broke:

- default solve also pulled `torch+cu130`
- downloaded `mlstac` model package imported `matplotlib`

Changes made:

- rebuilt env with `--torch-backend cu126`
- added `matplotlib`
- wrote `scripts/run_sen2sr.py` to:
  - load the pretrained model via `mlstac`
  - read workspace GeoTIFFs
  - preserve georeferencing on output

Command path used:

```bash
/workspace/envs/sen2sr-cu126/bin/python \
  /workspace/scripts/run_sen2sr.py \
  /workspace/data/derived/common_aoi/riyadh512/rgbn_10m_512.tif \
  /workspace/data/derived/common_aoi/riyadh512/sen2sr_rgbn_x4_512.tif \
  --model rgbn_x4 \
  --device cuda
```

### EvoLand `wsx4_spatrad`

| Item | Value |
|---|---|
| Repo source | `https://github.com/Evoland-Land-Monitoring-Evolution/sentinel2_superresolution.git` |
| Weights source | bundled ONNX model inside repo: `wsx4_spatrad.onnx` |
| Setup env | `envs/evoland` |
| Input used | single `rgbn_10m_512.tif` |
| Bands used | model expects `B02,B03,B04,B08`; wrapper reorders from workspace RGBN |
| Output | 4-band `2.5 m` GeoTIFF |
| Main run path | custom wrapper `scripts/run_evoland_onnx.py` |

Setup:

```bash
git clone https://github.com/Evoland-Land-Monitoring-Evolution/sentinel2_superresolution.git /workspace/external/sentinel2_superresolution
uv venv /workspace/envs/evoland --python 3.11
uv pip install --python /workspace/envs/evoland/bin/python onnxruntime rasterio pyyaml numpy
```

What broke:

- nothing major in the ONNX path
- stock CLI was not the right fit because it expects Theia/L1C-style product folders rather than plain GeoTIFF chips

Changes made:

- bypassed the repo CLI entirely
- inspected model YAML and ONNX shape
- wrote `scripts/run_evoland_onnx.py`

Command path used:

```bash
/workspace/envs/evoland/bin/python \
  /workspace/scripts/run_evoland_onnx.py \
  /workspace/data/derived/common_aoi/riyadh512/rgbn_10m_512.tif \
  /workspace/data/derived/common_aoi/riyadh512/evoland_wsx4_2p5m_512.tif \
  --tile-size 256 \
  --threads 8
```

### L1BSR

| Item | Value |
|---|---|
| Repo source | `https://github.com/centreborelli/L1BSR.git` |
| Weights source | repo-provided pretrained path used by `main.py` |
| Setup env | `envs/l1bsr-cu126` |
| Input used | single `rgbn_10m_512.tif` |
| Bands used | repo expects `B02,B03,B04,B08`; wrapper reorders from workspace RGBN |
| Output | 4-band `5 m` GeoTIFF |
| Main run path | custom wrapper `scripts/run_l1bsr.py` |

Setup:

```bash
git clone https://github.com/centreborelli/L1BSR.git /workspace/external/L1BSR
uv venv /workspace/envs/l1bsr-cu126 --python 3.11
uv pip install --python /workspace/envs/l1bsr-cu126/bin/python --torch-backend cu126 torch torchvision numpy scikit-image rasterio
```

What broke:

- nothing major in setup
- main issue is conceptual: repo is meant for L1B-style misalignment setting, while our input is L2A

Changes made:

- wrote `scripts/run_l1bsr.py` to:
  - reorder bands
  - call repo `main.py`
  - restore georeferencing

Command path used:

```bash
/workspace/envs/l1bsr-cu126/bin/python \
  /workspace/scripts/run_l1bsr.py \
  /workspace/data/derived/common_aoi/riyadh512/rgbn_10m_512.tif \
  /workspace/data/derived/common_aoi/riyadh512/l1bsr_5m_512.tif \
  --device cuda \
  --task superresolution
```

### DiffFuSR RGB Checkpoint

| Item | Value |
|---|---|
| Repo source | `https://github.com/NorskRegnesentral/DiffFuSR.git` |
| Weights source | Hugging Face model repo: `https://huggingface.co/NorskRegnesentralSTI/DiffFuSR` |
| Setup env | `envs/difffusr` |
| Input used | single `rgbn_10m_512.tif` |
| Bands used | current working path uses RGB only: `B04,B03,B02` |
| Output | RGB `2.5 m` GeoTIFF |
| Main run path | custom wrapper `scripts/run_difffusr_rgb.py` |

Setup:

```bash
git clone https://github.com/NorskRegnesentral/DiffFuSR.git /workspace/external/DiffFuSR
git clone https://huggingface.co/NorskRegnesentralSTI/DiffFuSR /workspace/external/DiffFuSR-hf
uv venv /workspace/envs/difffusr --python 3.11
uv pip install --python /workspace/envs/difffusr/bin/python --torch-backend cu126 -r /workspace/external/DiffFuSR/requirements.txt
```

What broke:

- checkpoint was saved on `cuda:3`
- newer PyTorch / Lightning safe-loading behavior broke the stock checkpoint loader
- repo scripts assume specific OpenSR-test-style directory layout

Changes made:

- loaded checkpoint manually with `torch.load(..., weights_only=False, map_location='cpu')`
- instantiated model class directly from repo registry
- loaded `state_dict` manually
- wrote `scripts/run_difffusr_rgb.py`

Command path used:

```bash
PYTHONPATH=/workspace/external/DiffFuSR \
  /workspace/envs/difffusr/bin/python \
  /workspace/scripts/run_difffusr_rgb.py \
  /workspace/data/derived/common_aoi/riyadh512/rgbn_10m_512.tif \
  /workspace/data/derived/common_aoi/riyadh512/difffusr_rgb_2p5m_512.tif \
  --device cuda \
  --crop-size 512
```

What is still not done:

- full 12-band SR + fusion pipeline
- fusion checkpoint/path cleanup

### Satlas 8-image ESRGAN

| Item | Value |
|---|---|
| Repo source | `https://github.com/allenai/satlas-super-resolution.git` |
| Weights source | GCS checkpoint: `https://storage.googleapis.com/satlas-satellite-super-resolution/esrgan_8S2.pth` |
| Setup env | `envs/satlas` |
| Input used | same AOI, but converted to `16x16` stacked PNG tiles from 8 scenes |
| Bands used | `B04,B03,B02` across 8 dates |
| Output | RGB `2.5 m` GeoTIFF after post-georeferencing |
| Main run path | repo `ssr.infer_grid` plus workspace preprocess/postprocess wrappers |

Setup:

```bash
git clone https://github.com/allenai/satlas-super-resolution.git /workspace/external/satlas-super-resolution
curl -L https://storage.googleapis.com/satlas-satellite-super-resolution/esrgan_8S2.pth -o /workspace/external/satlas-weights/esrgan_8S2.pth
uv venv /workspace/envs/satlas --python 3.11
uv pip install --python /workspace/envs/satlas/bin/python --torch-backend cu126 basicsr==1.4.2 lpips numpy==1.26.4 scikit-image Pillow opencv-python kornia wandb git+https://github.com/openai/CLIP.git open_clip_torch torch torchvision rasterio
```

What broke:

- `basicsr 1.4.2` was incompatible with newer `torchvision`
- after downgrading torch/torchvision, NumPy ABI became incompatible
- repo inference is not geospatial and expects stacked PNGs, not GeoTIFFs

Changes made:

- pinned:
  - `torch==2.1.0`
  - `torchvision==0.16.0`
  - `numpy==1.26.4`
- wrote `scripts/prepare_satlas_grid_input.py`
- wrote `scripts/georef_satlas_output.py`
- used repo `ssr.infer_grid` instead of `ssr.infer` so the same `5.12 km x 5.12 km` AOI could be covered

Command path used:

```bash
/workspace/envs/satlas/bin/python \
  /workspace/scripts/prepare_satlas_grid_input.py \
  --output-root /workspace/data/derived/satlas_grid/input/riyadh512 \
  --revisits 8 \
  --crop-size 512 \
  --tile-size 32

cd /workspace/external/satlas-super-resolution && \
  PYTHONPATH=/workspace/external/satlas-super-resolution \
  /workspace/envs/satlas/bin/python -m ssr.infer_grid \
  -opt /workspace/data/derived/satlas_grid/infer_riyadh512.yml

/workspace/envs/satlas/bin/python \
  /workspace/scripts/georef_satlas_output.py \
  /workspace/data/raw/sentinel-2-l2a/riyadh/S2A_MSIL2A_20241016T072901_R049_T38RPN_20241016T104047/rgbn_10m.tif \
  /workspace/data/derived/satlas_grid/output/riyadh512/stitched_sr.png \
  /workspace/data/derived/common_aoi/riyadh512/satlas_rgb_2p5m_512.tif \
  --crop-size 512
```

### WorldStrat Exploratory Wrapper

| Item | Value |
|---|---|
| Repo source | `https://github.com/worldstrat/worldstrat.git` |
| Weights source | repo checkpoint: `pretrained_model/model.ckpt` |
| Setup env | `envs/worldstrat` |
| Input used | first 8 Riyadh revisits, cropped from `multispectral_10m.tif` |
| Bands used | `B02,B03,B04,B05,B06,B07,B08,B8A,B11,B12`, with zero-filled missing bands for checkpoint compatibility |
| Output | exploratory RGB output |
| Main run path | custom wrapper `scripts/run_worldstrat.py` |

Setup:

```bash
git clone https://github.com/worldstrat/worldstrat.git /workspace/external/worldstrat
uv venv /workspace/envs/worldstrat --python 3.10
uv pip install --python /workspace/envs/worldstrat/bin/python --torch-backend cu126 torch torchvision pytorch-lightning==1.9.0 kornia==0.6.3 wandb rasterio tifffile pandas natsort pytorch-msssim global_land_mask
```

What broke:

- newer PyTorch safe-loading behavior required explicit non-default checkpoint handling
- released checkpoint behavior is tied closely to native dataset assumptions and patch shapes

Changes made:

- wrote `scripts/run_worldstrat.py`
- manually loaded checkpoint with `weights_only=False`
- padded missing channels so the checkpoint could run

Command path used:

```bash
PYTHONPATH=/workspace/external/worldstrat \
  /workspace/envs/worldstrat/bin/python \
  /workspace/scripts/run_worldstrat.py \
  --device cuda \
  --output /workspace/data/derived/worldstrat/riyadh_worldstrat_rgb_3p2m.tif
```

Why this is still exploratory:

- it runs, but the adaptation is not faithful enough to claim a trustworthy SR benchmark result on our Riyadh chips

## Repro Checklist

Use this checklist before rerunning anything:

| Check | What to verify |
|---|---|
| Base data exists | `data/manifests/riyadh_s2_selected.json` and the scene folders under `data/raw/sentinel-2-l2a/riyadh/` |
| Common AOI exists | `data/derived/common_aoi/riyadh512/rgbn_10m_512.tif` and `multispectral_10m_512.tif` |
| GPU available | `nvidia-smi` works and shows the NVIDIA P100 |
| GDAL installed | `gdalinfo --version` works |
| Correct env | use the exact env listed for each model |
| Correct torch backend | prefer `cu126` envs for the PyTorch models on this machine |
| Weights downloaded | check external weight paths listed below |
| Disk space | DiffFuSR and Hugging Face checkpoints are large |

Weight / artifact paths to verify:

| Model | Path |
|---|---|
| OpenSR | auto-managed by package |
| SEN2SRLite | auto-downloaded under `external/models/sen2sr/` by wrapper |
| EvoLand | `/workspace/external/sentinel2_superresolution/src/sentinel2_superresolution/models/wsx4_spatrad.onnx` |
| L1BSR | repo-provided files inside `/workspace/external/L1BSR` |
| DiffFuSR | `/workspace/external/DiffFuSR-hf/logs/blindsrsnf_aniso_worldstrat_degraded_harmfac_10000_large/version_7/checkpoints/last.ckpt` |
| Satlas | `/workspace/external/satlas-weights/esrgan_8S2.pth` |
| WorldStrat | `/workspace/external/worldstrat/pretrained_model/model.ckpt` |

## Known Issues

| Model | Known issue | Current workaround |
|---|---|---|
| OpenSR | stock CLI OOMs on this GPU | use `scripts/run_opensr_lowmem.py` |
| SEN2SRLite | model package import requires extra plotting dependency | keep `matplotlib` installed in env |
| EvoLand | stock CLI expects Theia/L1C product layout | use `scripts/run_evoland_onnx.py` |
| L1BSR | intended for L1B-style data rather than L2A | use only as a practical test, not a like-for-like benchmark against L2A-focused models |
| DiffFuSR | stock checkpoint loading breaks with newer PyTorch/Lightning | use `scripts/run_difffusr_rgb.py` manual checkpoint path |
| DiffFuSR | full 12-band fusion path not yet wired | current working path is RGB checkpoint only |
| Satlas | requires repo-era torch/torchvision/numpy versions | keep `envs/satlas` pinned as documented |
| Satlas | inference input must be stacked PNGs, not GeoTIFFs | use `prepare_satlas_input.py` or `prepare_satlas_grid_input.py` |
| Satlas | output is not georeferenced by repo | use `georef_satlas_output.py` |
| WorldStrat | current wrapper is exploratory only | do not treat current result as a trustworthy production benchmark |
| s2super | still blocked by `buteo` / TensorFlow-era API drift | not production-ready in this workspace yet |

## One-Command Reruns

These assume the shared `5.12 km x 5.12 km` AOI already exists.

### Recreate Shared AOI

```bash
/workspace/envs/pc-download/bin/python /workspace/scripts/crop_geotiff.py \
  /workspace/data/raw/sentinel-2-l2a/riyadh/S2A_MSIL2A_20241016T072901_R049_T38RPN_20241016T104047/rgbn_10m.tif \
  /workspace/data/derived/common_aoi/riyadh512/rgbn_10m_512.tif --size 512

/workspace/envs/pc-download/bin/python /workspace/scripts/crop_geotiff.py \
  /workspace/data/raw/sentinel-2-l2a/riyadh/S2A_MSIL2A_20241016T072901_R049_T38RPN_20241016T104047/multispectral_10m.tif \
  /workspace/data/derived/common_aoi/riyadh512/multispectral_10m_512.tif --size 512
```

### OpenSR

```bash
/workspace/envs/opensr-cu126/bin/python /workspace/scripts/run_opensr_lowmem.py \
  /workspace/data/derived/common_aoi/riyadh512/rgbn_10m_512.tif \
  --device cuda --batch-size 1 --num-workers 0 --clean
```

### SEN2SRLite

```bash
/workspace/envs/sen2sr-cu126/bin/python /workspace/scripts/run_sen2sr.py \
  /workspace/data/derived/common_aoi/riyadh512/rgbn_10m_512.tif \
  /workspace/data/derived/common_aoi/riyadh512/sen2sr_rgbn_x4_512.tif \
  --model rgbn_x4 --device cuda
```

### EvoLand

```bash
/workspace/envs/evoland/bin/python /workspace/scripts/run_evoland_onnx.py \
  /workspace/data/derived/common_aoi/riyadh512/rgbn_10m_512.tif \
  /workspace/data/derived/common_aoi/riyadh512/evoland_wsx4_2p5m_512.tif \
  --tile-size 256 --threads 8
```

### L1BSR

```bash
/workspace/envs/l1bsr-cu126/bin/python /workspace/scripts/run_l1bsr.py \
  /workspace/data/derived/common_aoi/riyadh512/rgbn_10m_512.tif \
  /workspace/data/derived/common_aoi/riyadh512/l1bsr_5m_512.tif \
  --device cuda --task superresolution
```

### DiffFuSR RGB

```bash
PYTHONPATH=/workspace/external/DiffFuSR /workspace/envs/difffusr/bin/python /workspace/scripts/run_difffusr_rgb.py \
  /workspace/data/derived/common_aoi/riyadh512/rgbn_10m_512.tif \
  /workspace/data/derived/common_aoi/riyadh512/difffusr_rgb_2p5m_512.tif \
  --device cuda --crop-size 512
```

### Satlas 8-image Grid

```bash
/workspace/envs/satlas/bin/python /workspace/scripts/prepare_satlas_grid_input.py \
  --output-root /workspace/data/derived/satlas_grid/input/riyadh512 \
  --revisits 8 --crop-size 512 --tile-size 32

cd /workspace/external/satlas-super-resolution && \
  PYTHONPATH=/workspace/external/satlas-super-resolution \
  /workspace/envs/satlas/bin/python -m ssr.infer_grid \
  -opt /workspace/data/derived/satlas_grid/infer_riyadh512.yml

/workspace/envs/satlas/bin/python /workspace/scripts/georef_satlas_output.py \
  /workspace/data/raw/sentinel-2-l2a/riyadh/S2A_MSIL2A_20241016T072901_R049_T38RPN_20241016T104047/rgbn_10m.tif \
  /workspace/data/derived/satlas_grid/output/riyadh512/stitched_sr.png \
  /workspace/data/derived/common_aoi/riyadh512/satlas_rgb_2p5m_512.tif \
  --crop-size 512
```

### WorldStrat Exploratory

```bash
PYTHONPATH=/workspace/external/worldstrat /workspace/envs/worldstrat/bin/python /workspace/scripts/run_worldstrat.py \
  --device cuda \
  --output /workspace/data/derived/worldstrat/riyadh_worldstrat_rgb_3p2m.tif
```

## Recommended Choices

| Goal | Best choice | Why |
|---|---|---|
| Best quality-for-speed | SEN2SRLite RGBN x4 | Very fast, low memory, direct `2.5 m` output, geospatially straightforward. |
| Best for multispectral ambition | DiffFuSR | Strongest roadmap toward all-band SR, though only RGB path is fully working here today. |
| Best for time-series | Satlas 8-image ESRGAN | Only fully working true multi-image model in this workspace. |
| Easiest to operationalize | EvoLand `wsx4_spatrad` | ONNX model, deterministic wrapper, no heavy diffusion runtime. |
| Best modern diffusion demo | OpenSR LDSR-S2 | Strong packaging and geospatial workflow, but slower than the simpler models. |
