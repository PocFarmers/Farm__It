# Fallback approach without GeoPandas: use only shapely + rasterio and write GeoJSON manually.
import json
from pathlib import Path
import numpy as np
from shapely.geometry import shape, box, mapping
from shapely.ops import unary_union
import rasterio

aoi_path = Path("/mnt/data/farmit_kinshasa_brazzaville_bean.geojson")
raster_path = Path("/mnt/data/temperature_reprojected_wgs84.tif")
out_path = Path("/mnt/data/tiled_from_raster.geojson")

assert aoi_path.exists(), f"AOI file not found: {aoi_path}"
assert raster_path.exists(), f"TIF file not found: {raster_path}"

# Load AOI (as shapely geometries)
with open(aoi_path, "r", encoding="utf-8") as f:
    gj = json.load(f)

features = []
if gj.get("type") == "FeatureCollection":
    features = gj["features"]
elif gj.get("type") == "Feature":
    features = [gj]
else:
    features = [dict(type="Feature", properties={}, geometry=gj)]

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

            out_features.append({
                "type": "Feature",
                "properties": {"row": j, "col": i, "raster_val": val},
                "geometry": mapping(tile_clip)
            })

# Write GeoJSON
fc = {"type": "FeatureCollection", "features": out_features}
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(fc, f)

# Return the path so the UI shows a download link
str(out_path)