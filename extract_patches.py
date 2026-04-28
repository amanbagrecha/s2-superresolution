"""Extract comparison patches from SR model outputs as PNGs for the presentation."""

import numpy as np
import rasterio
from rasterio.windows import from_bounds
from pathlib import Path
from PIL import Image

BASE = Path("C:/work/tec/s2-superresolution")
OUT = BASE / "slides" / "images"
OUT.mkdir(parents=True, exist_ok=True)

RGB_BANDS = {
    "rgbn_10m.tif": [0, 1, 2],
    "sen2sr_rgbn_x4.tif": [0, 1, 2],
    "evoland_wsx4_2p5m.tif": [2, 1, 0],
    "l1bsr_5m.tif": [2, 1, 0],
    "difffusr_rgb_2p5m.tif": [0, 1, 2],
    "satlas_rgb_2p5m.tif": [0, 1, 2],
    "sr.tif": [0, 1, 2],  # OpenSR: B04,B03,B02,B08
}

LABELS = {
    "rgbn_10m.tif": "input_10m",
    "sen2sr_rgbn_x4.tif": "sen2sr",
    "evoland_wsx4_2p5m.tif": "evoland",
    "l1bsr_5m.tif": "l1bsr",
    "difffusr_rgb_2p5m.tif": "difffusr",
    "satlas_rgb_2p5m.tif": "satlas",
    "sr.tif": "opensr",
}


def to_rgb_uint8(arr, rgb_idx):
    rgb = arr[rgb_idx].astype(np.float64)
    valid = rgb[rgb > 0]
    if valid.size == 0:
        return np.zeros((*rgb.shape[1:], 3), dtype=np.uint8)
    p2, p98 = np.percentile(valid, 2), np.percentile(valid, 98)
    if p98 > p2:
        rgb = (rgb - p2) / (p98 - p2)
    return np.clip(rgb * 255, 0, 255).astype(np.uint8).transpose(1, 2, 0)


def save_overview(filepath, name, rgb_idx, size=512):
    with rasterio.open(filepath) as ds:
        arr = ds.read()
    rgb = to_rgb_uint8(arr, rgb_idx)
    img = Image.fromarray(rgb).resize((size, size), Image.LANCZOS)
    img.save(OUT / f"{name}_overview.png")
    print(f"  {name}_overview.png ({size}x{size})")


def save_geo_patch(filepath, name, rgb_idx, bounds, target_px=256):
    with rasterio.open(filepath) as ds:
        win = from_bounds(*bounds, transform=ds.transform)
        win = win.intersection(rasterio.windows.Window(0, 0, ds.width, ds.height))
        if win.width < 2 or win.height < 2:
            print(f"  SKIP {name} (patch outside extent)")
            return False
        arr = ds.read(window=win)
    rgb = to_rgb_uint8(arr, rgb_idx)
    img = Image.fromarray(rgb).resize((target_px, target_px), Image.LANCZOS)
    img.save(OUT / f"{name}.png")
    print(f"  {name}.png ({target_px}x{target_px})")
    return True


# Patch A: urban area within DiffFuSR extent (works for all except Satlas)
# DiffFuSR: 668180-670740 E, 2732992-2735552 N
patch_a_cx, patch_a_cy = 669200, 2734000
patch_a_size = 500  # 1km x 1km
PATCH_A = (patch_a_cx - patch_a_size, patch_a_cy - patch_a_size,
           patch_a_cx + patch_a_size, patch_a_cy + patch_a_size)

# Patch B: within Satlas extent (works for all models)
# Satlas: 669300-669620 E, 2734112-2734432 N (320m)
patch_b_cx, patch_b_cy = 669460, 2734272
patch_b_size = 150  # 300m x 300m (fits within Satlas 320m)
PATCH_B = (patch_b_cx - patch_b_size, patch_b_cy - patch_b_size,
           patch_b_cx + patch_b_size, patch_b_cy + patch_b_size)

all_files = list(LABELS.keys())

# Overviews
print("Full overview images:")
for fname in all_files:
    save_overview(BASE / fname, LABELS[fname], RGB_BANDS[fname])

# Patch A: urban (all models except Satlas)
print("\nPatch A (urban, 1km):")
for fname in all_files:
    label = LABELS[fname]
    save_geo_patch(BASE / fname, f"patch_a_{label}", RGB_BANDS[fname], PATCH_A)

# Patch B: satlas-compatible (all models)
print("\nPatch B (satlas area, 300m):")
for fname in all_files:
    label = LABELS[fname]
    save_geo_patch(BASE / fname, f"patch_b_{label}", RGB_BANDS[fname], PATCH_B)

# Performance chart
print("\nGenerating performance chart...")
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

models = ['SEN2SRLite', 'L1BSR', 'EvoLand', 'Satlas', 'DiffFuSR', 'OpenSR']
runtime = [9.1, 9.0, 29.6, 34.8, 83.2, 136.8]
gpu_mem = [0.44, 1.20, 0.0, 0.59, 9.75, 4.25]
colors = ['#2ecc71', '#27ae60', '#3498db', '#e67e22', '#e74c3c', '#9b59b6']

fig, ax = plt.subplots(figsize=(10, 5))
ax.scatter(runtime, gpu_mem, s=200, c=colors, edgecolors='white', linewidth=2, zorder=5)
for i, m in enumerate(models):
    ax.annotate(m, (runtime[i], gpu_mem[i]), textcoords="offset points",
                xytext=(10, 8), fontsize=11, fontweight='bold')
ax.set_xlabel('Runtime (seconds)', fontsize=13)
ax.set_ylabel('Peak GPU Memory (GB)', fontsize=13)
ax.set_title('Speed vs GPU Cost', fontsize=15, fontweight='bold')
ax.grid(True, alpha=0.3)
ax.set_xlim(-5, 155)
ax.set_ylim(-0.5, 11)
plt.tight_layout()
fig.savefig(OUT / "perf_chart.png", dpi=150, bbox_inches='tight')
print("  perf_chart.png")

print("\nDone!")
