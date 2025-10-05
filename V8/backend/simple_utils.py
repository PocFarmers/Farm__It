#!/usr/bin/env python3
"""
Version simplifiée du module utilitaire pour éviter les problèmes de compatibilité NumPy.
"""

import json
import subprocess
import sys
from pathlib import Path


def run_reproject_script(input_path, output_path=None):
    """
    Exécute le script de reprojection existant.
    """
    if output_path is None:
        output_path = input_path.with_name(input_path.stem + "_wgs84.tif")
    
    # Utiliser le script de reprojection existant
    cmd = [sys.executable, "reproject.py", str(input_path), str(output_path)]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print(f"✓ Reprojection terminée : {output_path}")
        return output_path
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors de la reprojection: {e}")
        print(f"stdout: {e.stdout}")
        print(f"stderr: {e.stderr}")
        raise


def run_raster_script(aoi_path, raster_path, output_path=None):
    """
    Exécute le script de rasterisation existant.
    """
    if output_path is None:
        output_path = Path("tiled_from_raster.geojson")
    
    # Modifier temporairement le script toraster.py pour utiliser les bons chemins
    script_content = f'''# Fallback approach without GeoPandas: use only shapely + rasterio and write GeoJSON manually.
import json
from pathlib import Path
import numpy as np
from shapely.geometry import shape, box, mapping
from shapely.ops import unary_union
import rasterio

aoi_path = Path("{aoi_path}")
raster_path = Path("{raster_path}")
out_path = Path("{output_path}")

assert aoi_path.exists(), f"AOI file not found: {{aoi_path}}"
assert raster_path.exists(), f"TIF file not found: {{raster_path}}"

# Load AOI (as shapely geometries)
with open(aoi_path, "r", encoding="utf-8") as f:
    gj = json.load(f)

features = []
if gj.get("type") == "FeatureCollection":
    features = gj["features"]
elif gj.get("type") == "Feature":
    features = [gj]
else:
    features = [dict(type="Feature", properties={{}}, geometry=gj)]

aoi_geoms = [shape(ft["geometry"]) for ft in features if ft.get("geometry")]
aoi_union = unary_union(aoi_geoms)

# Open raster and derive tile size from pixel size
with rasterio.open(raster_path) as src:
    transform = src.transform
    rast_bounds = src.bounds
    px_w = abs(transform.a)
    px_h = abs(transform.e)
    tile_size = max(px_w, px_h)

# Determine grid extent as intersection of AOI bounds and raster bounds
minx, miny, maxx, maxy = aoi_union.bounds
minx = max(minx, rast_bounds.left)
miny = max(miny, rast_bounds.bottom)
maxx = min(maxx, rast_bounds.right)
maxy = min(maxy, rast_bounds.top)

# Generate grid tiles
xs = np.arange(minx, maxx, tile_size)
ys = np.arange(miny, maxy, tile_size)

out_features = []
with rasterio.open(raster_path) as src:
    for i, x0 in enumerate(xs):
        x1 = min(x0 + tile_size, maxx)
        for j, y0 in enumerate(ys):
            y1 = min(y0 + tile_size, maxy)
            tile = box(x0, y0, x1, y1)
            if not tile.intersects(aoi_union):
                continue
            tile_clip = tile.intersection(aoi_union)
            if tile_clip.is_empty:
                continue
            # sample raster at centroid of tile_clip
            cen = tile_clip.centroid
            val = list(src.sample([(cen.x, cen.y)]))[0][0]
            try:
                val = float(val)
            except Exception:
                val = None

            out_features.append({{
                "type": "Feature",
                "properties": {{"row": j, "col": i, "raster_val": val}},
                "geometry": mapping(tile_clip)
            }})

# Write GeoJSON
fc = {{"type": "FeatureCollection", "features": out_features}}
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(fc, f)

print(f"✓ Rasterisation terminée : {{out_path}}")
'''
    
    # Écrire le script temporaire
    temp_script = Path("temp_raster_script.py")
    with open(temp_script, "w", encoding="utf-8") as f:
        f.write(script_content)
    
    try:
        # Exécuter le script temporaire
        cmd = [sys.executable, str(temp_script)]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print(f"✓ Rasterisation terminée : {output_path}")
        return output_path
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors de la rasterisation: {e}")
        print(f"stdout: {e.stdout}")
        print(f"stderr: {e.stderr}")
        raise
    finally:
        # Nettoyer le script temporaire
        if temp_script.exists():
            temp_script.unlink()


def process_raster_pipeline_simple(input_raster_path, aoi_path, output_dir=None):
    """
    Pipeline simplifié qui utilise les scripts existants.
    """
    input_raster_path = Path(input_raster_path)
    aoi_path = Path(aoi_path)
    
    if output_dir is None:
        output_dir = input_raster_path.parent
    else:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
    
    # Étape 1: Reprojection
    reprojected_path = output_dir / f"{input_raster_path.stem}_wgs84.tif"
    run_reproject_script(input_raster_path, reprojected_path)
    
    # Étape 2: Rasterisation
    geojson_path = output_dir / "tiled_from_raster.geojson"
    run_raster_script(aoi_path, reprojected_path, geojson_path)
    
    return {
        "input_raster": str(input_raster_path),
        "aoi": str(aoi_path),
        "reprojected_raster": str(reprojected_path),
        "output_geojson": str(geojson_path),
        "output_dir": str(output_dir)
    }
