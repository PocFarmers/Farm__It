#!/usr/bin/env python3
# reproject_to_wgs84.py
# Usage:
#   python reproject_to_wgs84.py /path/entree.tif /path/sortie_wgs84.tif
#   (le chemin de sortie est optionnel : sera dérivé si omis)

import sys
from pathlib import Path
import rasterio
from rasterio.warp import calculate_default_transform, reproject, Resampling
from rasterio.enums import Resampling as ResamplingEnum

def main():
    if len(sys.argv) < 2 or len(sys.argv) > 3:
        print("Usage: python reproject_to_wgs84.py <input.tif> [output_wgs84.tif]")
        sys.exit(1)

    in_path = Path(sys.argv[1])
    if len(sys.argv) == 3:
        out_path = Path(sys.argv[2])
    else:
        out_path = in_path.with_name(in_path.stem + "_wgs84.tif")

    dst_crs = "EPSG:4326"  # WGS84

    with rasterio.Env(GDAL_TIFF_INTERNAL_MASK=True):
        with rasterio.open(in_path) as src:
            # Calcule la géométrie/transform pour la reprojection
            transform, width, height = calculate_default_transform(
                src.crs, dst_crs, src.width, src.height, *src.bounds
            )

            # Prépare le profile de sortie
            profile = src.profile.copy()
            profile.update(
                {
                    "crs": dst_crs,
                    "transform": transform,
                    "width": width,
                    "height": height,
                    "compress": "lzw",
                    "tiled": True,
                    "predictor": 2 if profile.get("dtype", "uint16") in ("uint16", "int16", "float32", "float64") else 1,
                    "BIGTIFF": "IF_SAFER",
                }
            )

            # Conserve nodata si présent
            nodata = src.nodata
            if nodata is not None:
                profile["nodata"] = nodata

            # Écrit chaque bande reprojetée
            with rasterio.open(out_path, "w", **profile) as dst:
                for bidx in range(1, src.count + 1):
                    reproject(
                        source=rasterio.band(src, bidx),
                        destination=rasterio.band(dst, bidx),
                        src_transform=src.transform,
                        src_crs=src.crs,
                        dst_transform=transform,
                        dst_crs=dst_crs,
                        resampling=Resampling.bilinear if src.count == 1 else Resampling.nearest,
                        dst_nodata=nodata,
                    )

    print(f"OK ✓  Sortie écrite : {out_path}")

if __name__ == "__main__":
    main()
